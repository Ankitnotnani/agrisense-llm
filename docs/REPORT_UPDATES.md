# Report updates for the FINAL report (paste only what is true)

## A. After you run the Colab training (Chapter 5.4)

Replace "QLoRA training is currently in progress" with:

> QLoRA training was completed on a <N>-record subset of the derived instruction
> dataset on a single NVIDIA T4 GPU. Training ran for <epochs> epoch(s) with
> LoRA rank 16, alpha 32, learning rate 2e-4. Final training loss: <value>;
> final validation loss: <value>. Full 500K-record training remains future work
> due to compute limits.

Fill <N>, <epochs>, and the losses from the notebook's printed output.

## B. After you run the backend + RAG (Chapters 5.5-5.7, 6.6)

Update status table to:

| Component | Status |
|---|---|
| QLoRA Training | Completed on subset (full-scale training future work) |
| Knowledge Base | Completed (12 curated, source-attributed documents) |
| RAG Pipeline | Completed (FAISS + MiniLM embeddings, top-4 retrieval) |
| Backend | Completed (FastAPI, six-part structured output, safety layer) |
| Model Validation | <Completed after you run evaluation> |
| Four-Model Comparison | <Completed after you run evaluation> |
| Final Evaluation | <Completed after expert scoring> |

## C. Screenshots to add (Chapter 6)

1. Fig 6.1: screenshot of the React frontend running against the local backend.
2. Fig 6.2: screenshot of a real /advisory response (from http://localhost:8000/docs
   or the frontend) showing the six-part output with evidence.

## D. What NOT to write

- Do not claim 500K-record training finished. The subset run is honest and defensible.
- Do not invent evaluation scores. Run `evaluation/evaluate.py`, then score the
  qualitative columns with your team/mentor.
- Do not claim real-time weather or regional-language support (listed as future work).
