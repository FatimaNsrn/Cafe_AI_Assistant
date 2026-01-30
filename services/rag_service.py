from pathlib import Path
import chromadb
from chromadb.config import Settings

from sentence_transformers import SentenceTransformer

# ---- PATHS (ROOT LEVEL) ----

ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data"
CHROMA_DIR = ROOT_DIR / "chroma_db"

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"

# Load embedding model once
embedding_model = SentenceTransformer(EMBED_MODEL_NAME)

print("📥 Starting ingestion...")
print("DATA DIR:", DATA_DIR)
print("CHROMA DIR:", CHROMA_DIR)


class CafeRAG:
    def __init__(self):
        self.client = chromadb.Client(
            settings=Settings(
                persist_directory=str(CHROMA_DIR),
                anonymized_telemetry=False,
                is_persistent=True,
            )
        )


        self.collection = self.client.get_or_create_collection(
            name="diyar_cafe_knowledge"
        )

    def ingest_files(self):
        documents = []
        metadatas = []
        ids = []

        for filename in ["cafe_info.txt", "menu.txt"]:
            path = DATA_DIR / filename
            print("Reading:", path)
            print("Exists?", path.exists())



            with open(path, "r", encoding="utf-8") as f:
                text = f.read()

            # simple chunking
            chunks = self.chunk_text(text, chunk_size=500)

            for i, chunk in enumerate(chunks):
                doc_id = f"{filename}_{i}"

                documents.append(chunk)
                metadatas.append({"source": filename})
                ids.append(doc_id)

        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
            )
            print(f"✅ Added {len(documents)} chunks to Chroma.")
            print("📂 Chroma folder contents:", list(CHROMA_DIR.iterdir()))


            

    def chunk_text(self, text, chunk_size=500):
        paragraphs = text.split("\n\n")

        chunks = []
        current = ""

        for p in paragraphs:
            if len(current) + len(p) <= chunk_size:
                current += p + "\n\n"
            else:
                chunks.append(current)
                current = p + "\n\n"

        if current:
            chunks.append(current)

        return chunks

    def query(self, query_text, top_k=4):
        results = self.collection.query(
            query_texts=[query_text],
            n_results=top_k,
        )

        return results["documents"][0]
