# Intercom AI Assistant with Human Handoff — Demo

A small, runnable demo of a support chat assistant that answers only from a
product manual, cites its source, never invents prices, keeps a transcript,
and hands off to a human when it is unsure or the customer is upset.

## How it works

1. The manual (`manual.md`) is split into sections.
2. Each question is matched against the sections (keyword scoring — plain code).
3. If a section matches confidently, the assistant answers from that section
   and cites it. With an OpenAI-compatible API key it can rephrase the
   answer; without a key it quotes the manual directly, so the demo runs
   with zero setup.
4. If nothing matches, the question is about pricing not in the manual, or
   the customer sounds angry, the assistant hands off to a human and says so.
5. Every exchange is appended to `transcript.jsonl`.

## Run it

```bash
python3 assistant.py "How do I reset my password?"
python3 assistant.py "How much does the Enterprise plan cost?"
python3 assistant.py "This is broken and I am furious, fix it now!"
python3 -m pytest -q   # or: python3 test_assistant.py
```

Optional LLM rephrasing (your own key, your own cost):

```bash
export OPENAI_API_KEY=...        # or any OpenAI-compatible endpoint
export OPENAI_BASE_URL=https://api.openai.com/v1
export OPENAI_MODEL=gpt-4o-mini
```

## Measuring wrong answers

`eval.py` runs a labeled question set and reports how many answers were
correct, handed off, or wrong — the check to run before any real launch:

```bash
python3 eval.py
```

## Intercom integration

In production the same `answer()` function sits behind an Intercom webhook:
incoming conversation parts are answered with the cited reply, and a handoff
assigns the conversation to a human teammate with the transcript attached.
