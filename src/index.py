import chromadb
from sentence_transformers import SentenceTransformer
from chunker import load_chunks

MODEL_NAME = "all-MiniLM-L6-v2"
DB_FOLDER = "chroma_db"

model = SentenceTransformer(MODEL_NAME)
client = chromadb.PersistentClient(path=DB_FOLDER)
collection = client.get_or_create_collection(name="brief")


def build_index(pdf_path):
    chunks = load_chunks(pdf_path)
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts).tolist()
    ids = [f"chunk-{i}" for i in range(len(chunks))]
    metadatas = [{"page": c["page"]} for c in chunks]
    collection.upsert(ids=ids, documents=texts, embeddings=embeddings, metadatas=metadatas)
    return len(chunks)


def search(question, n_results=3):
    query_vector = model.encode([question]).tolist()
    results = collection.query(query_embeddings=query_vector, n_results=n_results)
    hits = []
    for doc, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
        hits.append({"text": doc, "page": meta["page"], "distance": dist})
    return hits


if __name__ == "__main__":
    count = build_index("data/product_brief.pdf")
    print("Stored", count, "chunks")
    for hit in search("What material is the jacket?"):
        print(round(hit["distance"], 3), "| page", hit["page"], "|", hit["text"][:80])