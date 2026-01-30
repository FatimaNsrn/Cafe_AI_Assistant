from services.rag_service import CafeRAG

rag = CafeRAG()
rag.ingest_files()

print("✅ Diyar Café knowledge base ingested into ChromaDB.")
