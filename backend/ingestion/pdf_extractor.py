import fitz

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)

    pages = [] # initialize an empty list to store the extracted text from each page

    for page_num, page in enumerate(doc): # Iterate through each page in the PDF
        text = page.get_text() # Extract text from the current page
        pages.append(
            {
                "page": page_num + 1,
                "text": text
            }
        ) # Append the extracted text to the list

    return pages # Return the list of extracted text from all pages
