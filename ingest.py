import os
import re
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
DATA_DIR = "data"
def load_documents(folder=DATA_DIR):
    # read every pdf and keep the text of each page with its source
    pages = []
    for file_name in sorted(os.listdir(folder)):
        if not file_name.endswith(".pdf"):
            continue
        reader = PdfReader(os.path.join(folder, file_name))
        print(f"{file_name} : {len(reader.pages)} pages")
        for i, page in enumerate(reader.pages):
            pages.append({
                "source": file_name,
                "page": i + 1,
                "text": page.extract_text() or ""
            })
    return pages

def clean_text(text):
    # remove strange font codes like /G50
    text = re.sub(r"/G\d+", " ", text)
    # remove the dots of the table of contents
    text = re.sub(r"\.{4,}", " ", text)
    # lines are cut in the middle of sentences, so join them
    text = text.replace("\n", " ")
    # double spaces -> one space
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_pages(pages):
    # clean every page and drop the empty ones
    cleaned = []
    for p in pages:
        text = clean_text(p["text"])
        if len(text) == 0:
            continue
        cleaned.append({"source": p["source"], "page": p["page"], "text": text})
    return cleaned

def split_into_chunks(pages, chunk_size=800, chunk_overlap=150):
    # cut each page in chunks, the page stays in the metadata
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[". ", " ", ""],
        keep_separator="end"
    )
    chunks = []
    for p in pages:
        for i, piece in enumerate(splitter.split_text(p["text"])):
            chunks.append({
                "id": f"{p['source']}_p{p['page']}_c{i}",
                "text": piece,
                "source": p["source"],
                "page": p["page"]
            })
    return chunks


if __name__ == "__main__":
    pages = load_documents()
    pages = clean_pages(pages)
    print("pages after cleaning :", len(pages))

    chunks = split_into_chunks(pages)
    print("number of chunks :", len(chunks))

    # look at 2 chunks with their metadata
    for c in chunks[5:7]:
        print("\n", {k: c[k] for k in ["id", "source", "page"]})
        print(c["text"])