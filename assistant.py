"""Support assistant demo: answer from the manual, cite, or hand off.

Plain code decides retrieval and handoff. An LLM, if configured, only
rephrases the retrieved manual text — it never invents facts.
"""
import json, os, re, sys, urllib.request
from dataclasses import dataclass

MANUAL = os.path.join(os.path.dirname(__file__), "manual.md")
TRANSCRIPT = os.path.join(os.path.dirname(__file__), "transcript.jsonl")
ANGER = {"furious", "angry", "broken", "useless", "terrible", "refund", "lawyer", "cancel now"}
STOP = set("the a an is are do does how can i my me to of in on for and or what when where why".split())

@dataclass
class Section:
    title: str
    body: str

def load_sections(path=MANUAL):
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"^##\s+", text, flags=re.M)[1:]
    return [Section(p.split("\n", 1)[0].strip(), p.split("\n", 1)[1].strip()) for p in parts]

def stem(w):
    for suf in ("ing", "es", "s", "e"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w

def tokens(s):
    return {stem(w) for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}

def retrieve(question, sections):
    q = tokens(question)
    scored = []
    for sec in sections:
        score = len(q & tokens(sec.title)) * 3 + len(q & tokens(sec.body))
        scored.append((score, sec))
    scored.sort(key=lambda x: -x[0])
    return scored[0] if scored else (0, None)

def rephrase(question, section):
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    payload = {"model": model, "messages": [
        {"role": "system", "content": "Answer only from the manual text. "
         "If it does not contain the answer, say you do not know. Never invent prices."},
        {"role": "user", "content": f"Manual section '{section.title}':\n{section.body}\n\nQuestion: {question}"}]}
    req = urllib.request.Request(base + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["choices"][0]["message"]["content"].strip()

def answer(question, sections=None, log=True):
    sections = sections or load_sections()
    low = question.lower()
    if any(w in low for w in ANGER):
        result = {"action": "handoff", "reason": "customer upset",
                  "reply": "I am sorry about this. I am connecting you to a human teammate now."}
    elif any(w.lower() not in " ".join(x.title + " " + x.body for x in sections).lower()
             for w in re.findall(r"\b[A-Z][a-z]+\b", question[1:])):
        # A named thing the manual never mentions (e.g. an Enterprise plan):
        # never guess — hand off instead of quoting a different plan's price.
        result = {"action": "handoff", "reason": "named item not in manual",
                  "reply": "I do not have that in our manual, so I will connect you to a human teammate."}
    else:
        score, sec = retrieve(question, sections)
        if sec is None or score < 2:
            result = {"action": "handoff", "reason": "not in manual",
                      "reply": "I do not have that in our manual, so I will connect you to a human teammate."}
        else:
            text = rephrase(question, sec) or sec.body.replace("\n", " ")
            result = {"action": "answer", "source": sec.title,
                      "reply": f"{text}\n\nSource: manual section \"{sec.title}\"."}
    if log:
        with open(TRANSCRIPT, "a", encoding="utf-8") as f:
            f.write(json.dumps({"question": question, **result}) + "\n")
    return result

if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "How do I reset my password?"
    print(answer(q)["reply"])
