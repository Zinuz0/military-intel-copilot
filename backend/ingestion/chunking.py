from backend.ingestion.text_cleaner import clean_text


def chunking_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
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

    for page in pages:
        cleaned = clean_text(page["text"])
        if not cleaned:
            continue
        
        for text in chunking_text(cleaned, chunk_size, overlap):
            chunk_records.append({
                "chunk_index": chunk_index,
                "page": page["page"],
                "text": text
            })
            chunk_index += 1

    return chunk_records