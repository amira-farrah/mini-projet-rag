import chromadb
from sentence_transformers import SentenceTransformer
from ingest import load_documents, clean_pages, split_into_chunks
DB_DIR = "chroma_db"
COLLECTION = "date_palm"
MODEL_NAME = "all-MiniLM-L6-v2"
def get_model():
    return SentenceTransformer(MODEL_NAME)
def build_index():
    pages = clean_pages(load_documents())
    chunks = split_into_chunks(pages)
    # chunks -> vectors
    model = get_model()
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, normalize_embeddings=True)
    print("embeddings shape :", embeddings.shape)
    # put everything in chroma
    client = chromadb.PersistentClient(path=DB_DIR)
    try: # delete the old one if I run it again
        client.delete_collection(COLLECTION)
    except Exception:
        pass
    collection = client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})
    collection.add(
        ids=[c["id"] for c in chunks],
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=[{"source": c["source"], "page": c["page"]} for c in chunks]
    )
    return collection
if __name__ == "__main__":
    collection = build_index()
    print("vectors indexed :", collection.count())
    print("vector dimension :", get_model().get_embedding_dimension())