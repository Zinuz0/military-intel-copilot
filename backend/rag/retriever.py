import faiss
import numpy as np
from backend.ingestion.embedding_service import model
from backend.database.vector_store import index

def retrieve_chunks(query, k = 5):
    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    query_embedding = np.array(
        query_embedding, 
        dtype="float32"
        )

    distances, indices = index.search(query_embedding, k)

    return[
        {
            "index" : int(idx), 
            "similarity" : float(score)
        }
    ]

    # the flow is that the retriever takes a query, generates its embedding using the same model used for generating embeddings of the chunks, and then searches the FAISS index for the top k most similar chunks based on their embeddings. The function returns a list of dictionaries containing the indices of the retrieved chunks and their corresponding similarity scores. the dictionaries would look like this: {"index": 0, "similarity": 0.95}, where "index" is the index of the chunk in the database and "similarity" is the similarity score between the query and the chunk. the query would look like this: "What is the capital of France?" and the retriever would return the most relevant chunks that contain information related to the query.