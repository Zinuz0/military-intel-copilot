import requests

def generate_answer(query, context):

    prompt = f"""
    You are a document analysis assistant.

    Answer using ONLY the supplied context.

    Rules:
    1. Do not invent information.
    2. Cite document names and page numbers.
    3. Distinguish facts from interpretations.
    4. If context is insufficient, explicitly say so.

    CONTEXT:
    {context}

    QUESTION:
    {query}

    ANSWER:
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:3b",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1
                }
            },
            timeout=180
        )
    response = requests.post(

    response.raise_for_status()
    return response.json()["response"]