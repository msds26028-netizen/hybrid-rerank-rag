import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.chdir(os.path.dirname(os.path.dirname(__file__)))
from rag import load_chunks, HybridIndex, answer

IDX = HybridIndex().build(load_chunks("data"))

def test_expansion_adds_terms():
    assert len(IDX.expand_query("graph database")) > len("graph database")

def test_hybrid_retrieval():
    cases = {"Cypher MERGE avoid duplicates": "neo4j_cypher.md",
             "Airflow DAG scheduling": "etl_elt.md",
             "dplyr pipe ggplot": "r_basics.md",
             "BM25 reciprocal rank fusion hybrid": "rag.md",
             "missing values fillna": "pandas.md"}
    for q, src in cases.items():
        assert IDX.retrieve(q, 3)[0]["source"] == src, q

def test_answer_has_citation():
    text, _ = answer(IDX, "What is multi-head attention?", show=False)
    assert "transformers.md" in text
