import faiss
import numpy as np

dimension = 384

index = faiss.IndexFlatL2(dimension)  # Create a flat (brute-force) index for L2 distance. meaning it will compute the Euclidean distance between vectors. 

def store_embeddings(embeddings):

    vectors = np.array(
        embeddings,
        dtype = "float32"
    )

    ids = np.asarray(
        vector_ids, dtype="int64"
    ) 

    index.add_with_ids(vectors, ids)
         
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
    # returns a list of dictionaries containing the vector_id and score for each of the top k results, excluding any results with an id of -1 (which indicates no match found).
    # eg: [{"vector_id": 1, "score": 0.123}, {"vector_id": 2, "score": 0.456}, ...]
    # where vector_id : 1 could be vector such as [0.1, 0.2, 0.3] and score : 0.123 is the distance between the query and the vector with id 1.