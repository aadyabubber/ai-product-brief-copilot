# AI Product Brief Copilot

**Live demo:** https://ai-pd-brief.streamlit.app/

A small RAG (retrieval-augmented generation) app that answers questions about one sample product brief, a fictional denim jacket called the Northfold Lumen. It answers only from that brief, and says "I don't know" when the brief doesn't cover the question.

Built by Aadya Bubber as a portfolio project.

## How it works

```
PDF → split into sections (keeping page numbers) → embed each section
    → store in ChromaDB → for a question: find the closest sections
    → Gemini writes an answer using only those sections → shown with sources
```

1. **Read the PDF** with PyMuPDF, one paragraph at a time.
2. **Split** the paragraphs into sections of up to 500 characters, never cutting a paragraph and never crossing a page.
3. **Embed** each section with `all-MiniLM-L6-v2` (sentence-transformers), which turns text into 384 numbers that capture its meaning.
4. **Store** the sections, page numbers, and numbers in ChromaDB, a local vector database.
5. **Search** for the sections closest to the question, then **answer** with Gemini, using a prompt that restricts it to those sections.
6. **Show** the answer, with the matching sections in a "Sources" panel.

## Tools and why we chose them

| Part | Tool | Main alternatives |
|---|---|---|
| PDF reading | PyMuPDF | pdfplumber, pypdf, Docling (better on tables, more setup) |
| Embeddings | sentence-transformers, all-MiniLM-L6-v2 | BGE and E5 models (more accurate, larger), hosted embedding APIs |
| Vector store | ChromaDB | FAISS, Qdrant, pgvector (for production or existing Postgres) |
| Answer model | Gemini 2.5 Flash (free tier) | OpenAI or Claude APIs, a local model through Ollama |
| Interface | Streamlit | Gradio, or FastAPI with a separate front end |
| Hosting | Streamlit Community Cloud | Hugging Face Spaces |

The full reasoning for each choice, with its alternatives, shortcomings, and interview notes, is in [`docs/document.md`](docs/document.md).

## Results

The test set is 25 questions written from the brief, in [`evals.py`](evals.py). Each answer is judged by Gemini against the expected fact, and the verdicts are saved in [`results/judgments.json`](results/judgments.json).

- **Judge result (2026-12-02, current prompt):** 25 of 25 answers passed.
- **Limit of this result:** the judge has not yet been tested on a wrong answer, so we don't know yet whether it would catch one. The test set is also small and written by us, so it doesn't show how the app handles questions users would really ask.
- **Earlier keyword check:** a simpler word-matching check passed 19 of the first 20 answers. Four answers were correct but worded differently from the expected word, so the judge is the main measure.

## Known limits

- **One document only.** The app is built for this one sample brief. It doesn't handle other documents.
- **Search can miss.** If the right section isn't among the closest matches, the answer will be wrong or "I don't know." We've tested retrieval on three questions, not on the full set.
- **No citations in the answer text.** Page numbers appear in the Sources panel, not inside the answer.
- **Free-tier limits.** The app uses Gemini's free tier, which has a daily request allowance. When it runs out, the page shows an error until the next day.
- **Cold start on the demo.** The free host puts the app to sleep when it's idle. The first visit after a quiet spell can take a minute or more while the search index is rebuilt.
- **Text goes to Google.** Questions and the brief's sections are sent to Gemini's API.

## Run it on your computer

Requires Python 3.13 and a Gemini API key from Google AI Studio.

```
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
```

Create a file named `.env` in the project folder with one line:

```
GEMINI_API_KEY=your-key-here
```

Start the app:

```
streamlit run app.py
```

To run the test set and save the answers, then judge them:

```
python save_answers.py
python judge.py
```

Both scripts stop by themselves when the daily Gemini quota runs out, and they pick up where they left off the next day.

## Project files

- `app.py`: the Streamlit page
- `src/answer.py`: the Gemini answer step
- `src/index.py`: the search index (ChromaDB and embeddings)
- `src/chunker.py`: splits the PDF into sections
- `evals.py`: the 25-question test set
- `save_answers.py`: saves the answers to `results/answers.json`
- `judge.py`: judges the saved answers and writes `results/judgments.json`
- `docs/document.md`: full explanations, decisions, and the problems log
