from pymongo import MongoClient
from bson import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGODB_URI"))

db = client["military_intelligence"] 

documents = db["documents"]
chunks_collection = db["chunks"]

def save_document(filename, pages, chunks):
    document =  {
        
        "filename": filename,
        "total_pages": len(pages),
        "status": "processed",
    }

    result = documents.insert_one(document)
    document_id = result.inserted_id

    chunk_records = []

    for i, chunk in enumerate(chunks):
        chunk_records.append({
            "document_id": document_id,
            "chunk_index": i,
            "text": chunk,
        })

    if chunk_records:
        chunks_collection.insert_many(chunk_records)
        
    return document_id


def get_chunks_by_indices(indices):
    return list(
        chunks_collection.find({
            "vector_id": {"$in": indices}
        })
    ) 
    # what this function does is it takes a list of indices as input and queries the chunks_collection in the MongoDB database to find all documents where the vector_id field matches any of the provided indices. It returns a list of matching chunk documents. eg would be if the indices are [1, 2, 3], it will return all chunks that have vector_id equal to 1, 2, or 3. is this any similar to faiss? faiss is a library for efficient similarity search and clustering of dense vectors, while this function is specifically querying a MongoDB collection to retrieve documents based on their vector_id field. faiss would be used to perform the actual similarity search on the embeddings, while this function retrieves the corresponding chunks from the database based on the indices returned by faiss.
    

## what this entire file does is it establishes a connection to a MongoDB database, defines functions to save documents and their corresponding chunks, and provides a function to retrieve chunks based on their indices. The `save_document` function saves the document metadata and its chunks into the database, while the `get_chunks_by_indices` function retrieves chunks that match the provided vector indices. 
# eg of how saved docs in mongodb would look like is:
# {
#     "_id": ObjectId("64f1e5c2e4b0b1a2c3d4e5f6"),
#     "filename": "example.pdf",
#     "total_pages": 10,
#     "status": "processed"
# } this would be a chunk or a document? this would be a document, the chunks would be stored in the chunks_collection and would look like:
# {
#     "_id": ObjectId("64f1e5c2e4b0b1a2c3d4e5f7"),
#     "document_id": ObjectId("64f1e5c2e4b0b1a2c3d4e5f6"),
#     "chunk_index": 0,
#     "text": "This is the text of the first chunk." 
# } so many chunks would be associated with a single document, each chunk having its own index and text content. The `document_id` field in the chunk document links it back to the corresponding document in the documents collection.