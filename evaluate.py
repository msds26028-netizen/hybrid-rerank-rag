"""Compare retrieval methods with Hit@1 and MRR on a small labelled question set."""
from rag import HybridIndex, load_chunks
import numpy as np

QA = [("What is a DataFrame?", "pandas.md"), ("How do I join two tables in pandas?", "pandas.md"),
      ("What does MATCH do in Cypher?", "neo4j_cypher.md"), ("What is a relationship in a graph database?", "neo4j_cypher.md"),
      ("Why use ELT with Snowflake?", "etl_elt.md"), ("What is Apache Airflow?", "etl_elt.md"),
      ("What is self-attention?", "transformers.md"), ("Difference between BERT and GPT", "transformers.md"),
      ("How does RAG reduce hallucination?", "rag.md"), ("What is Graph RAG?", "rag.md"),
      ("How do I plot with ggplot2?", "r_basics.md"), ("R vector creation", "r_basics.md"),
      ("What is a list comprehension?", "python_basics.md"), ("How to remove duplicates in SQL?", "data_cleaning_sql.md")]

idx = HybridIndex().build(load_chunks("data"))
methods = {
    "BM25 only": lambda q: [idx.chunks[i] for i in idx.sparse_rank(q)],
    "Dense only": lambda q: [idx.chunks[i] for i in idx.dense_rank(q)],
    "Hybrid RRF": lambda q: [idx.chunks[i] for i in idx.hybrid_search(q)],
    "Full pipeline": lambda q: idx.retrieve(q, 10),
}
print(f"{'Method':<15}{'Hit@1':>8}{'MRR':>8}")
for name, fn in methods.items():
    hits, rr = [], []
    for q, src in QA:
        srcs = [c["source"] for c in fn(q)]
        hits.append(srcs[0] == src)
        rr.append(1 / (srcs.index(src) + 1) if src in srcs else 0)
    print(f"{name:<15}{np.mean(hits):>8.2f}{np.mean(rr):>8.2f}")
