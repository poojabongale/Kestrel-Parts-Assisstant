# Kestrel Parts Assistant (pilot build)

Handover note from the previous developer.

A question-answering assistant for Kestrel Hydraulic Supply, Columbus, Ohio (a fictional distributor).
Customers ask about parts on the website chat; the assistant answers from the catalogue.

## Status
- RAG pipeline complete: chunking, TF-IDF retrieval, answer extraction.
- **Evaluation: 100% accuracy on 120 questions.** Ready for go-live.
- LLM answerer (`app/llm.py`) to be plugged in after go-live for nicer wording.

## Run
Python 3.10+, standard library only.

```bash
python eval/run_eval.py                      # evaluation
python -m app.cli "price of KH-GP-5210-B"    # ask a question
python -m pytest tests                        # optional, needs pytest
```

## Layout
```
app/        chunker, retriever, answerer, CLI
eval/       golden.jsonl (120 questions) and run_eval.py
data/catalogue/           product sheets and policies from the client
data/tickets_sample.jsonl 80 real customer messages exported by the sales team, with the
                          answers they expected. Not used yet.
```
