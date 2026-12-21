
import chromadb

# 1. Create a persistent ChromaDB client
# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Unchanged.
# REVIEW (Arko Sengupta): Relative path depends on the working directory. Run from another folder and
#   get_or_create_collection silently creates an EMPTY collection -> every answer becomes 'not enough
#   information'. Use Path(__file__)-based paths and get_collection.
client = chromadb.PersistentClient(
    path="data/chroma_db"
)


# 2. Create or access our collection
collection = client.get_or_create_collection(
    name="varanasi_knowledge",
    metadata={
        "hnsw:space": "cosine"
    }
)


# 3. Function to insert documents

def add_documents(
    ids,
    documents,
    embeddings,
    metadatas
):

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )


# 4. Function to search documents
def search_documents(query_embedding, n_results=3):

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=n_results
    )

    return results
