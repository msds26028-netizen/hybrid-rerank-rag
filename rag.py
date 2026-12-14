"""Advanced hybrid RAG.

Pipeline:
  pre-retrieval : query expansion (pseudo-relevance feedback)
  retrieval     : sparse BM25  +  dense LSA vectors, fused with Reciprocal Rank Fusion
  post-retrieval: re-ranking of the fused candidates + context compression
  generation    : LLM (if an API key is set) or offline extractive generator
"""
import argparse
import glob
import os
import pickle
import re

import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

from generator import generate, STOP

INDEX_FILE = "index.pkl"
TOKEN = re.compile(r"[a-z0-9_]+")


def tokenize(text):
    return [w for w in TOKEN.findall(text.lower()) if w not in STOP and len(w) > 1]


# 1. Document processing: sentence-window chunks --------------------------------
def load_chunks(folder, size=2, overlap=1):
    chunks = []
    for path in sorted(glob.glob(os.path.join(folder, "*.md"))):
        raw = open(path, encoding="utf-8").read()
        title = next((l[2:] for l in raw.splitlines() if l.startswith("# ")), "")
        lines = [l.strip() for l in raw.splitlines() if l.strip() and not l.startswith("#")]
        for i in range(0, len(lines), max(1, size - overlap)):
            chunks.append({"source": os.path.basename(path), "title": title,
                           "text": f"{title}: " + " ".join(lines[i:i + size])})
            if i + size >= len(lines):
                break
    return chunks


# 2. Indexing: one sparse and one dense index -----------------------------------
class HybridIndex:
    def build(self, chunks, dims=64):
        self.chunks = chunks
        texts = [c["text"] for c in chunks]
        self.bm25 = BM25Okapi([tokenize(t) for t in texts])
        self.tfidf = TfidfVectorizer(stop_words="english", sublinear_tf=True, ngram_range=(1, 2))
        X = self.tfidf.fit_transform(texts)
        self.svd = TruncatedSVD(n_components=min(dims, len(texts) - 1), random_state=42)
        self.dense = self._norm(self.svd.fit_transform(X))
        return self

    @staticmethod
    def _norm(v):
        return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

    def sparse_rank(self, query):
        return list(np.argsort(-self.bm25.get_scores(tokenize(query))))

    def dense_scores(self, query):
        return self.dense @ self._norm(self.svd.transform(self.tfidf.transform([query])))[0]

    def dense_rank(self, query):
        return list(np.argsort(-self.dense_scores(query)))

    # 3a. Pre-retrieval: query expansion ---------------------------------------
    def expand_query(self, query, n_docs=2, n_terms=4):
        """Pseudo-relevance feedback: add frequent terms of the top BM25 chunks."""
        top = self.sparse_rank(query)[:n_docs]
        q = set(tokenize(query))
        counts = {}
        for i in top:
            for w in tokenize(self.chunks[i]["text"]):
                if w not in q:
                    counts[w] = counts.get(w, 0) + 1
        extra = sorted(counts, key=lambda w: -counts[w])[:n_terms]
        return query + " " + " ".join(extra) if extra else query

    # 3b. Retrieval: Reciprocal Rank Fusion -------------------------------------
    def hybrid_search(self, query, k=10, c=60):
        fused = {}
        for ranking in (self.sparse_rank(query), self.dense_rank(query)):
            for r, i in enumerate(ranking[:50]):
                fused[i] = fused.get(i, 0) + 1 / (c + r + 1)
        return sorted(fused, key=lambda i: -fused[i])[:k]

    # 3c. Post-retrieval: re-ranking -------------------------------------------
    def rerank(self, query, candidates, k=3):
        """Score each candidate on term coverage of the ORIGINAL query plus dense similarity."""
        q = set(tokenize(query))
        dense = self.dense_scores(query)
        scored = []
        for i in candidates:
            words = set(tokenize(self.chunks[i]["text"]))
            coverage = len(q & words) / max(1, len(q))
            scored.append((0.6 * coverage + 0.4 * float(dense[i]), i))
        scored.sort(reverse=True)
        return [dict(self.chunks[i], score=s) for s, i in scored[:k]]

    def retrieve(self, query, k=3, verbose=False):
        expanded = self.expand_query(query)
        candidates = self.hybrid_search(expanded)
        hits = self.rerank(query, candidates, k)
        if verbose:
            print(f"Expanded query: {expanded}")
        return compress(query, hits)

    def save(self):
        pickle.dump(self, open(INDEX_FILE, "wb"))

    @staticmethod
    def load():
        return pickle.load(open(INDEX_FILE, "rb"))


def compress(query, hits):
    """Context compression: keep only sentences that share a term with the query."""
    q = set(tokenize(query))
    out = []
    for h in hits:
        body = h["text"][len(h["title"]) + 2:]
        sents = [s for s in re.split(r"(?<=[.!?])\s+", body) if q & set(tokenize(s))]
        out.append(dict(h, text=f"{h['title']}: " + " ".join(sents or [body])))
    return out


def build_index(folder="data"):
    idx = HybridIndex().build(load_chunks(folder))
    idx.save()
    print(f"Indexed {len(idx.chunks)} chunks (BM25 + dense) from {folder}/")
    return idx


def answer(idx, question, k=3, show=True):
    hits = idx.retrieve(question, k, verbose=show)
    if show:
        print("Re-ranked, compressed context:")
        for h in hits:
            print(f"  {h['score']:.3f}  [{h['source']}] {h['text'][:90]}...")
    return generate(question, hits), hits


def main():
    p = argparse.ArgumentParser(description="Advanced hybrid RAG")
    p.add_argument("question", nargs="*")
    p.add_argument("--rebuild", action="store_true")
    p.add_argument("-k", type=int, default=3)
    a = p.parse_args()
    idx = build_index() if a.rebuild or not os.path.exists(INDEX_FILE) else HybridIndex.load()
    qs = [" ".join(a.question)] if a.question else iter(lambda: input("\nQuestion (blank to quit): "), "")
    for q in qs:
        text, _ = answer(idx, q, a.k)
        print("\nAnswer:", text)


if __name__ == "__main__":
    main()
