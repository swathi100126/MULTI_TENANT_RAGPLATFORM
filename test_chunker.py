from rag.chunker import split_text_into_chunks

sample_text = """
Artificial Intelligence helps computers perform intelligent tasks.
Machine Learning is a subset of Artificial Intelligence.
Deep Learning uses neural networks to learn complex patterns.
RAG stands for Retrieval Augmented Generation.
RAG helps language models answer using external documents.
Embeddings convert text into numerical representations.
Vector databases help find semantically similar information.
"""

chunks = split_text_into_chunks(
    text=sample_text,
    chunk_size=10,
    overlap=2
)

for index, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {index}:")
    print(chunk)