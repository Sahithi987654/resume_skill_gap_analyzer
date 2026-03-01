import pdfplumber
from pathlib import Path

class ResumeExtractor:
    def __init__(self):
        pass

    def extract_text(self, pdf_path: str) -> str:
        """
        Extracts text while maintaining visual layout and column integrity.
        """
        text = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text(layout=True)
                    if page_text:
                        text.append(page_text)
            
            return "\n".join(text)
        except Exception as e:
            return f"Error extracting PDF: {str(e)}"

if __name__ == "__main__":
    extractor = ResumeExtractor()