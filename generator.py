"""Answer generation step of the RAG pipeline.

If GROQ_API_KEY or OPENAI_API_KEY is set, the retrieved context and the question
are sent to a large language model. Otherwise an offline extractive generator is
used, so the project runs without any API key or internet connection.
"""
import json
import os
import re
import urllib.request

PROMPT = (
    "Answer the question using ONLY the context below. "
    "If the answer is not in the context, say you don't know. "
    "Cite sources in square brackets like [pandas.md].\n\n"
    "Context:\n{context}\n\nQuestion: {question}\nAnswer:"
)


def build_prompt(question, chunks):
    context = "\n\n".join(f"[{c['source']}] {c['text']}" for c in chunks)
    return PROMPT.format(context=context, question=question)


def _llm(prompt):
    if os.getenv("GROQ_API_KEY"):
        url, key, model = ("https://api.groq.com/openai/v1/chat/completions",
                           os.environ["GROQ_API_KEY"], os.getenv("LLM_MODEL", "llama-3.1-8b-instant"))
    elif os.getenv("OPENAI_API_KEY"):
        url, key, model = ("https://api.openai.com/v1/chat/completions",
                           os.environ["OPENAI_API_KEY"], os.getenv("LLM_MODEL", "gpt-4o-mini"))
    else:
        return None
    body = json.dumps({"model": model, "temperature": 0,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(url, body, {"Authorization": f"Bearer {key}",
                                             "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


_WORD = re.compile(r"[a-z0-9_]+")
STOP = set("a an the is are was were of to in on for and or with by as at be it its this that what which how why "
           "do does did from into than then can use used using about who when where".split())


def _terms(text):
    return {w for w in _WORD.findall(text.lower()) if w not in STOP and len(w) > 1}


def extractive_answer(question, chunks, max_sentences=3):
    """Pick the sentences from the retrieved chunks that overlap most with the question."""
    q = _terms(question)
    scored = []
    for rank, c in enumerate(chunks):
        body = c["text"]
        if c.get("title") and body.startswith(c["title"] + ": "):
            body = body[len(c["title"]) + 2:]
        for s in re.split(r"(?<=[.!?])\s+", body):
            overlap = len(q & _terms(s))
            if overlap:
                scored.append((overlap - 0.1 * rank, s.strip(), c["source"]))
    if not scored:
        return "I don't know based on the provided documents."
    scored.sort(key=lambda x: -x[0])
    picked, seen = [], set()
    for item in scored:
        if item[1] not in seen:
            seen.add(item[1])
            picked.append(item)
        if len(picked) == max_sentences:
            break
    return " ".join(f"{s} [{src}]" for _, s, src in picked)


def generate(question, chunks):
    prompt = build_prompt(question, chunks)
    try:
        out = _llm(prompt)
    except Exception as e:  # network or key problem -> fall back
        print(f"(LLM call failed: {e}; using offline extractive generator)")
        out = None
    return out if out else extractive_answer(question, chunks)
