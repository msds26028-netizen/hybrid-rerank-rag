# Retrieval-Augmented Generation (RAG)
Retrieval-Augmented Generation combines a retriever with a large language model. Before the model answers, relevant passages are fetched from an external knowledge source and added to the prompt, so the answer is grounded in those passages.
RAG reduces hallucination, lets the model use private or recent documents without retraining, and makes answers traceable to their sources.
A basic RAG pipeline has an indexing phase and a query phase. In indexing, documents are loaded, split into chunks, converted to embedding vectors and stored in a vector database such as FAISS, Chroma, Pinecone or Weaviate.
In the query phase, the question is embedded, the most similar chunks are retrieved by cosine similarity, and the chunks plus the question are passed to the language model, which generates the answer.
Sparse retrieval uses keyword-based scores such as TF-IDF or BM25. Dense retrieval uses neural embeddings that capture meaning. Hybrid retrieval combines both, for example with Reciprocal Rank Fusion.
Advanced RAG adds steps before and after retrieval: query rewriting or expansion before, and re-ranking or context compression after.
Other variants include Graph RAG, which retrieves from a knowledge graph, Agentic RAG, where an agent decides when and where to retrieve, Self-RAG, where the model critiques its own retrieval, and Corrective RAG, which checks retrieved documents and falls back to web search when they are poor.
RAG is evaluated on retrieval quality (precision, recall, MRR) and answer quality (faithfulness and relevance), for example with the RAGAS framework.
