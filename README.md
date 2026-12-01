# Healthcare FAQ Chatbot

A local retrieval-augmented generation (RAG) chatbot that answers administrative questions using **86 fictional clinic FAQs**. The Streamlit demo compares **MiniLM** and **TF-IDF** on the same questions while keeping the answer model and prompt the same.

## How it works

1. MiniLM uses sentence embeddings and ChromaDB to find related FAQs. TF-IDF ranks FAQs by weighted word overlap.
2. The selected method retrieves three passages.
3. Ollama runs Llama 3.2 (3B) locally and passes those passages to the model with the user's question.
4. Streamlit displays the generated answer and all three passages with their FAQ IDs and sources.

## Run the demo

Clone or download this repository and open its folder in VS Code. Install [Ollama](https://ollama.com/download) and keep it running. In a Windows terminal from the project folder, run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull llama3.2:3b
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the **Local URL** printed in the terminal. Choose MiniLM or TF-IDF in the sidebar. The first MiniLM query downloads the embedding model and builds the local Chroma index. The app runs independently of the notebook.

Try these questions:

- How do I move my appointment to another day?
- My video appointment lost its connection. What should I do?
- What is the exact price of an MRI at this clinic?

## Evaluation results

The notebook compares both methods on **20 questions**. Sixteen have a labeled FAQ and four ask for information missing from the dataset.

| Recorded result | MiniLM | TF-IDF |
|---|---:|---:|
| Labeled FAQ ranked first | 12/16 (75%) | 5/16 (31.25%) |
| Labeled FAQ in top three | 14/16 (87.5%) | 8/16 (50%) |
| Complete answers | 4/16 | 4/16 |
| Partial answers | 5/16 | 4/16 |
| Failed answers | 7/16 | 8/16 |
| Appropriate refusals on unanswerable questions | 4/4 | 4/4 |

MiniLM found the labeled evidence more often. Both methods still produced four complete answers. Even with the interpreter policy among the retrieved passages, the model sometimes said the FAQs did not provide the information. The results reflect a small fictional dataset and manual scoring.

## Project files

| File | Purpose |
|---|---|
| [app.py](app.py) | Streamlit demo with a retrieval selector and evidence display |
| [healthcare_faqs.json](healthcare_faqs.json) | Fictional clinic FAQ dataset |
| [healthcare_faq_chatbot.ipynb](healthcare_faq_chatbot.ipynb) | Retrieval comparison, recorded outputs, scoring, and limitations |
| [requirements.txt](requirements.txt) | Python dependencies |

Open the notebook with the project's Python environment to reproduce retrieval and review the recorded answer runs. Set `GENERATE_NEW_ANSWERS = True` to generate a fresh set with Ollama. Fresh answers require their own manual scoring.

This is a class project using fictional clinic information. Use it to explore retrieval and evidence grounding.
