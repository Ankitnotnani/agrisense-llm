# Submission checklist (morning of submission)

1. [ ] Run the Colab notebook (`training/AgriSense_QLoRA_Colab.ipynb`) - start this
   FIRST, it takes 1-2 hours on the free T4. Do everything else while it runs.
2. [ ] Install Ollama, `ollama pull llama3.1:8b`, start the backend
   (`uvicorn app.main:app --port 8000` from `backend/`).
3. [ ] Start the frontend: `npm install` then `npm run dev` from `frontend/`,
   open http://localhost:5173, log in, run 2-3 real questions from
   `evaluation/eval_set.csv`.
4. [ ] Screenshot the dashboard with a real six-part advisory (Fig 6.2) and the
   main interface (Fig 6.1).
5. [ ] When training finishes: note the real train/val losses, download
   `agrisense-adapter.zip`.
6. [ ] Optional: run `python evaluation/evaluate.py --provider ollama` for the
   automatic metrics table.
7. [ ] Update the report using `docs/REPORT_UPDATES.md` (only true claims).
8. [ ] Push the repo to GitHub and add the link to the report.
9. [ ] If the viva asks "is this the full 500K training?": answer honestly -
   subset training completed, full-scale training is future work; the dataset,
   RAG, backend and frontend are all complete and working.
