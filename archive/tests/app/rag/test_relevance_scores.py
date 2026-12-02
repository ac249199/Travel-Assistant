
from app.rag.hybrid_retriever import hybrid_search
from app.rag.reranker_service import rerank_documents


test_queries = [
    "What is the history of Kashi Vishwanath Temple?",
    "What is the significance of Ganga Aarti?",
    "Tell me about the history of Manikarnika Ghat.",
    "What are the famous festivals celebrated in Varanasi?",
    "What is the best hotel in Varanasi with a swimming pool?"
]


for query in test_queries:

    print("\n" + "=" * 70)
    print("QUERY:", query)

    documents = hybrid_search(
        query=query,
        n_results=15
    )

    reranked = rerank_documents(
        query=query,
        documents=documents
    )

    if not reranked:
        print("No documents retrieved.")
        continue

    for index, document in enumerate(reranked[:5], start=1):

        print(f"\nRank: {index}")
        print("Title:", document["metadata"].get("title"))
        print("Reranker Score:", document.get("reranker_score"))
        print("Content:", document["content"][:250])
