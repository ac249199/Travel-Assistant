
from app.rag.answer_generator import generate_answer


queries = [
    "What is the history of Kashi Vishwanath Temple?",
    "What is the significance of Ganga Aarti?",
    "What is the best hotel in Varanasi with a swimming pool?"
]

for query in queries:

    print("\n" + "=" * 70)
    print("QUESTION:", query)

    result = generate_answer(query)

    print("\nANSWER:")
    print(result["answer"])

    print("\nSOURCE IDS:")
    print(result["source_ids"])

    print("\nSOURCES:")
    print(result["sources"])
