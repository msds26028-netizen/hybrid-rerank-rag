# Transformers
The Transformer is a neural network architecture introduced in the 2017 paper "Attention Is All You Need" by Vaswani and colleagues. It replaced recurrence with attention, which allows the whole sequence to be processed in parallel.
Self-attention lets every token look at every other token. Each token is projected into a query, a key and a value vector. Attention weights are computed as softmax(QK^T / sqrt(d_k)) and used to take a weighted sum of the values.
Multi-head attention runs several attention operations in parallel so the model can attend to different kinds of relationships at once.
Because attention has no built-in sense of order, positional encodings are added to the token embeddings.
Each layer also contains a feed-forward network, residual connections and layer normalisation.
The original Transformer has an encoder and a decoder. Encoder-only models such as BERT are used for understanding tasks like classification. Decoder-only models such as GPT generate text one token at a time. Encoder-decoder models such as T5 are used for translation and summarisation.
Large language models are pre-trained on huge text corpora and then fine-tuned. The Hugging Face transformers library provides thousands of pre-trained models.
