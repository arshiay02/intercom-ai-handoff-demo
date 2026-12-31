from assistant import answer, load_sections
S = load_sections()
def test_answers_with_citation():
    r = answer("How do I reset my password?", S, log=False)
    assert r["action"] == "answer" and "Source:" in r["reply"]
def test_unknown_hands_off():
    assert answer("Do you support carrier pigeons?", S, log=False)["action"] == "handoff"
def test_angry_hands_off():
    assert answer("This is broken, I am furious", S, log=False)["action"] == "handoff"
def test_no_invented_price():
    r = answer("How much is the Enterprise plan?", S, log=False)
    assert r["action"] == "handoff" or "$" not in r["reply"].split("Source:")[0].replace("$29", "")
if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("pass", name)
