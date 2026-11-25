def chunking_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list:
    words = text.split()  
    chunks = [] 
    start = 0 
    
    while start < len(words):
        end = start + chunk_size  
        
        chunks.append(" ".join(words[start:end])) 

        start += chunk_size - overlap 

    return chunks

def chunk_pages(pages: list[dict], chunk_size: int = 500, overlap: int = 100) -> list[dict]:
    chunk_records = []
    chunk_index = 0
