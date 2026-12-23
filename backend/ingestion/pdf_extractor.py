import fitz

def extract_text_from_pdf(pdf_path) -> list[dict]:
    doc = fitz.open(pdf_path)

    pages = [] # initialize an empty list to store the extracted text from each page

    for page_num, page in enumerate(doc) :
        text = page.get_text() # Extract text from the current page
        pages.append(
            {
                "page": page_num + 1,
                "text": text
            }
        ) # Append the extracted text to the list

    return pages
