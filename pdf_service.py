from pypdf import PdfReader

def extract_pages(pdf_file):
    reader = PdfReader(pdf_file)
    pages = []
    for page_num, page in enumerate(reader.pages, start=1):
        pages.append({"page": page_num, "text": page.extract_text() or ""})
    return pages
