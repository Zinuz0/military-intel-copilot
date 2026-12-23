import faiss
import numpy as np
import os

dimension = 384

INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "data/faiss.index")

if os.path.exists(INDEX_PATH):
    index = faiss.read_index(INDEX_PATH)
else:
    index = faiss.IndexIDMap2(faiss.IndexFlatIP(dimension))

def store_embeddings(embeddings, vector_ids):
    vectors = np.array(
        embeddings,
        dtype = "float32"
    )

    ids = np.asarray(
        vector_ids, dtype="int64"
    ) 

    index.add_with_ids(vectors, ids)

    os.makedirs(os.path.dirname(INDEX_PATH), exist_ok=True)
    faiss.write_index(index, INDEX_PATH)


def search_embeddings(embedding, k=5):

    query = np.asarray(
        embedding, dtype="float32"
    ).reshape(1, -1)
    # Reshape the query to be a 2D array with one row eg: 
    # embedding = [0.1, 0.2, 0.3] -> query = [[0.1, 0.2, 0.3]]

    scores, ids = index.search(query, k)

    return [
        {"vector_id": int(i), "score": float(s)}
        for s, i in zip(scores[0], ids[0])
        if i != -1
    ]

def delete_embeddings(vector_ids):
    ids = np.asarray(
        vector_ids, dtype="int64"
    )
    index.remove_ids(ids)
    faiss.write_index(index, INDEX_PATH)