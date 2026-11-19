def chunking_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list:
    words = text.split()  # Split the text into words
    chunks = []  # Initialize an empty list to store the chunks

    start = 0  # Initialize the starting index for chunking

    while start < len(words):
        end = start + chunk_size  
        
        chunk = ' '.join(words[start:end]) 
        chunks.append(chunk)  

        start += chunk_size - overlap 

    return chunks
