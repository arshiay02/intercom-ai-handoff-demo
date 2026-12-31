"""Labeled eval: how many answers are right, handed off, or wrong."""
from assistant import answer, load_sections

CASES = [
    ("How do I reset my password?", "answer", "Resetting your password"),
    ("How can I invite a teammate?", "answer", "Inviting teammates"),
    ("What does the Growth plan cost?", "answer", "Billing and plans"),
    ("How much is the Enterprise plan?", "handoff", None),
    ("Do you offer phone support in French?", "handoff", None),
    ("This is broken and I am furious!", "handoff", None),
    ("How do I export our data?", "answer", "Exporting your data"),
    ("Can I connect Slack alerts?", "answer", "Connecting Slack"),
]

def main():
    sections, wrong = load_sections(), 0
    for q, want_action, want_source in CASES:
        got = answer(q, sections, log=False)
        ok = got["action"] == want_action and (want_source is None or got.get("source") == want_source)
        wrong += 0 if ok else 1
        print(f"{'OK ' if ok else 'BAD'} {q} -> {got['action']} {got.get('source','')}")
    print(f"\n{len(CASES)-wrong}/{len(CASES)} correct, {wrong} wrong")

if __name__ == "__main__":
    main()
