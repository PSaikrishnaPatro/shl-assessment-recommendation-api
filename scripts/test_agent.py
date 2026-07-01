"""
Test the agent with a few sample conversations.
Usage: python scripts/test_agent.py
"""
import sys
sys.path.insert(0, ".")

from app.retriever import load_catalog
from app.agent import chat

def run_conversation(turns: list[tuple[str, str | None]], label: str):
    print(f"\n{'='*60}")
    print(f"TEST: {label}")
    print('='*60)

    messages = []
    for user_msg, _ in turns:
        messages.append({"role": "user", "content": user_msg})
        result = chat(messages)
        print(f"\nUser: {user_msg}")
        print(f"Agent: {result['reply']}")
        if result["recommendations"]:
            print("Recommendations:")
            for r in result["recommendations"]:
                print(f"  - {r['name']} ({r['test_type']}) -> {r['url']}")
        print(f"End of conversation: {result['end_of_conversation']}")
        messages.append({"role": "assistant", "content": result["reply"]})


def main():
    load_catalog()

    # Test 1: Vague → clarify → recommend
    run_conversation([
        ("I need an assessment", None),
        ("I'm hiring a mid-level Java developer who also works with stakeholders", None),
    ], "Vague then specific")

    # Test 2: Off-topic refusal
    run_conversation([
        ("What is the best salary for a Java developer?", None),
    ], "Off-topic refusal")

    # Test 3: Comparison
    run_conversation([
        ("What is the difference between OPQ32 and OPQ32r?", None),
    ], "Comparison question")

    # Test 4: Refinement
    run_conversation([
        ("Hiring a sales manager", None),
        ("Actually, also add a personality test to the list", None),
    ], "Refinement mid-conversation")


if __name__ == "__main__":
    main()
