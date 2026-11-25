from backend.database.mongodb import get_chunks_by_indices

async def build_context(results):

    chunks = await asyncio.to_thread(
        [item["index"] for item in results]
    )   

    context = ""

    for chunk in chunks:
        context += f"""
        source: {chunk['filename']}
        Page: {chunk['page']}
        Content: { chunk['text'] }
        \n
        """

    return context

    # the context string would look like this:
    # source: example.pdf
    # Page: 1
    # Content: This is the text of the first chunk.
    # source: example.pdf
    # Page: 2
    # Content: This is the text of the second chunk.
    