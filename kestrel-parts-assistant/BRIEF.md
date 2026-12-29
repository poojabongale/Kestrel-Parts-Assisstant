# Take-home: should this go live?

**BAIS AI Engineering admission — Stage 2. Time: 3 to 4 hours. Submit within 72 hours of receiving this.**

## Situation
Kestrel Hydraulic Supply is a (fictional) 40-person distributor in Columbus, Ohio. A developer built
this parts assistant, reported "100% accuracy, ready for go-live", and left. The owner,
Ms. Keller, wants to switch it on in the website chat on Monday.

You are the engineer sent to the client site. Decide whether it goes live, and prove it.

## What to do
1. **Run it.** Reproduce the reported number. Then try it the way a customer would.
2. **Measure it properly.** Work out what the reported number actually measures. Build an
   evaluation you would stake your name on, and report the numbers before you change anything.
3. **Fix what matters most.** You will not fix everything in four hours. Choose, and say why.
   Re-run your evaluation and report before and after.
4. **Check the data**, not only the code. Tell the client anything they need to know about it.
5. **Design the LLM step on paper.** The owner wants "ChatGPT-style replies" later. Write the
   system prompt and the exact context you would send to the model for one question, say what
   could go wrong, and estimate the cost per 1,000 customer messages. State your assumptions
   (model, price per million tokens, tokens per message). You do not need an API key.

## What to submit
A zip or a repo link containing:
- Your code, with **git history** (commit as you work; one final commit is a bad sign).
- `REPORT.md`, two pages at most:
  - what the reported 100% measured, in two sentences
  - a before/after results table from your own evaluation
  - what you fixed, what you chose not to fix, and why
  - what you found in the data
  - the LLM design and cost estimate (step 5)
  - a go / no-go recommendation
- `MEMO.md`: a message to Ms. Keller, 150 words at most, no jargon. She does not know what
  retrieval or an eval is. She wants to know whether Monday is happening.
- `LOG.md`: rough time log, and where you used an AI assistant and for what.

## Rules
- Standard library is enough. You may add libraries if you justify them.
- AI coding assistants are allowed. You will defend every line and every number in a
  30-minute live session, and make a change to your code while we watch.
- Do not edit `data/tickets_sample.jsonl` labels to make numbers look better. If you think a
  label is wrong, say so in the report.

## How it is judged
We care more about what you measured and how you decided than about how much you built.
A small, honest fix with numbers beats a rewrite with none.
