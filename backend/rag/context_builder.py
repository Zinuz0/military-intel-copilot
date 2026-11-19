from backend.database.mongodb import get_chunks_by_indices

def build_context(results):
    chunks = get_chunks_by_indices(
        [item["index"] for item in results]
    ) # what this does is it takes the indices from the results and retrieves the corresponding chunks from the database. 

    context = ""

    for chunk in chunks:
        context += f"""
        source: {chunk['filename']}
        Page: {chunk['page']}
        Content: { chunk['text'] }
        \n
        """
    # what this does is it iterates through the retrieved chunks and constructs a context string that includes the source filename, page number, and the content of each chunk. This context can then be used for further processing or analysis.
    # so the flow is that the retriever retrieves the most relevant chunks based on the query, and then the context builder constructs a context string from those chunks to provide a comprehensive view of the relevant information.
    return context

    # the context string would look like this:
    # source: example.pdf
    # Page: 1
    # Content: This is the text of the first chunk.
    # source: example.pdf
    # Page: 2
    # Content: This is the text of the second chunk.
    