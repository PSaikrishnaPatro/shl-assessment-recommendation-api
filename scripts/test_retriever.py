"""
Run this to verify the retriever works correctly before building the API.
Usage: python scripts/test_retriever.py
"""
import sys
sys.path.insert(0, ".")  # so we can import from app/

from app.retriever import load_catalog, search

def main():
    load_catalog()

    test_queries = [
        "hiring a Java backend developer",
        "personality assessment for a manager",
        "numerical reasoning for graduate roles",
        "coding simulation for software engineers",
        "customer service call center agent",
    ]

    for query in test_queries:
        print(f"\nQuery: '{query}'")
        print("-" * 60)
        results = search(query, top_k=3)
        for r in results:
            print(f"  [{r['score']:.3f}] {r['name']} ({r['test_type_label']})")

if __name__ == "__main__":
    main()
