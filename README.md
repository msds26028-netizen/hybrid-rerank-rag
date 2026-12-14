# Hybrid Re-rank RAG (Advanced RAG)

**Author:** Junaid Shabir (MSDS26028) · Tools and Techniques for Data Science, ITU · Assignment 2, Task 2 (Implementation 2)

This repository implements **Advanced RAG**: it adds steps before, during and after retrieval to the naive pipeline.

## Approach

```
question -> [pre]  query expansion (pseudo-relevance feedback)
         -> [retrieve] BM25 (sparse) + LSA vectors (dense) -> Reciprocal Rank Fusion
         -> [post] re-ranking -> context compression
         -> generator -> answer with citations
```

| Stage | Technique | Code |
|---|---|---|
| Document processing | Sentence-window chunks (2 lines, 1 overlap) with the document title prefixed. | `load_chunks` |
| Indexing | Two indexes over the same chunks: a **BM25** keyword index (`rank_bm25`) and a **dense** index of 64-d LSA embeddings (TF-IDF + truncated SVD). | `HybridIndex.build` |
| Pre-retrieval | **Query expansion** by pseudo-relevance feedback: the most frequent terms of the top-2 BM25 chunks are appended to the question. | `expand_query` |
| Retrieval | **Hybrid search**: the BM25 ranking and the dense ranking are merged with **Reciprocal Rank Fusion**, score = Σ 1/(60 + rank). | `hybrid_search` |
| Post-retrieval | **Re-ranking**: candidates are rescored with 0.6 × coverage of the original question terms + 0.4 × dense similarity. **Context compression**: only sentences sharing a term with the question are kept. | `rerank`, `compress` |
| Generation | LLM via `GROQ_API_KEY` / `OPENAI_API_KEY`, or an offline extractive generator. Answers cite `[source.md]`. | `generator.py` |

**Document collection:** study notes on Python, Pandas, R, Neo4j/Cypher, ETL/ELT, RAG, Transformers and SQL data cleaning (`data/`).

## Setup
```bash
git clone <this repo>
cd hybrid-rerank-rag
pip install -r requirements.txt
# optional: export GROQ_API_KEY=your_key
```

## Run
```bash
python rag.py --rebuild "What does MERGE do in Cypher?"
python rag.py                 # interactive mode
python evaluate.py            # compare retrieval methods
python -m pytest -q           # tests
```

## Evaluation (`evaluate.py`, 14 labelled questions)

| Method | Hit@1 | MRR |
|---|---|---|
| BM25 only | 0.93 | 0.93 |
| Dense only | 0.93 | 0.94 |
| Hybrid RRF | 0.93 | 0.93 |
| Full pipeline | 0.93 | 0.93 |

On this small, clean collection every method finds the right document for 13 of 14 questions, so the extra stages do not change Hit@1 here. Their value shows on larger, noisier collections where keyword and semantic retrievers fail on different questions; the set-up makes it easy to test that by adding documents to `data/`.

## Dependencies
Python 3.9+, numpy, scikit-learn, rank_bm25, pytest.
