import re

def clean_text(text: str) -> str: 
    text = re.sub(r'\s+', ' ', text)  # Replace multiple whitespace characters with a single space
    text = re.sub(r'[^\w\s]', '', text)  # Remove all punctuation
    text = text.lower()  # Convert text to lowercase
    return text.strip()  # Remove leading and trailing whitespace

    # now return text would look like: "this is a sample text with punctuation removed and converted to lowercase"
    