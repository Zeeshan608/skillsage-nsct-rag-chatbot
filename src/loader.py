import re
from pathlib import Path

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Path to the PDF, calculated from this file's location
BASE_DIR = Path(__file__).resolve().parent.parent
PDF_PATH = BASE_DIR / "data" / "nsct_guide.pdf"


def load_pdf(pdf_path=PDF_PATH):
    """Read the PDF and return a list of pages: [{'page': 1, 'text': '...'}, ...]"""
    reader = PdfReader(str(pdf_path))
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = re.sub(r"[ \t]+", " ", text)      # collapse extra spaces
        text = re.sub(r"\n{3,}", "\n\n", text)   # collapse extra blank lines
        text = text.strip()

        if text:  # skip empty pages
            pages.append({"page": page_number, "text": text})

    return pages


def split_into_chunks(pages, chunk_size=1000, chunk_overlap=150):
    """Cut every page into overlapping chunks, keeping the page number."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = []
    for page in pages:
        for piece in splitter.split_text(page["text"]):
            chunks.append({"text": piece, "page": page["page"]})

    return chunks


def load_and_chunk(pdf_path=PDF_PATH):
    """Main function: PDF -> list of chunks."""
    pages = load_pdf(pdf_path)
    return split_into_chunks(pages)


if __name__ == "__main__":
    pages = load_pdf()
    chunks = split_into_chunks(pages)

    print(f"Pages with text : {len(pages)}")
    print(f"Total chunks    : {len(chunks)}")
    print("\n--- Sample chunk (chunk #10) ---")
    sample = chunks[min(10, len(chunks) - 1)]
    print(f"Page {sample['page']}:")
    print(sample["text"])