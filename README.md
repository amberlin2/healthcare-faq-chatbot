# 💬 Healthcare FAQ Chatbot

**Retrieval-augmented generation · IAN 620 Text Mining and NLP · UNC Greensboro**  
**Amber Locasto**

I built a local chatbot that answers administrative questions using **86 fictional clinic FAQs** about appointments, billing, the patient portal, and medical records. I started with a six-FAQ prototype and expanded it into a comparison of two search methods. I wanted to see how often each method found the right policy and how faithfully the chatbot used it.

## 🎬 Chatbot demo

![Early Streamlit chatbot answering a parking question and showing the supporting FAQ](images/chatbot-demo.png)

*Screenshot from my first Streamlit prototype. I asked where patients could park, and the chatbot showed the answer alongside FAQ `faq_004`. In the final app, the sidebar lets you switch between MiniLM and TF-IDF, and the evidence panel shows three passages.*

### A recorded exchange from the final evaluation

| Step | What happened |
| --- | --- |
| Question | “I cannot fill out the registration forms online. What can I do?” |
| MiniLM answer | “You can pick up a paper registration form at reception and arrive 30 minutes early to complete it [faq_023].” |
| Evidence check | `faq_023` ranked first and supported both details. I scored the answer **2/2** for completeness. |

## 🔧 How the chatbot works

1. **Load the FAQs.** Python validates the JSON records and combines each question and answer into a searchable passage. Each passage keeps its FAQ ID, topic, and source.
2. **Rank the passages.** MiniLM searches by meaning, and TF-IDF searches by weighted word overlap. The selected method returns its three highest-ranked passages.
3. **Generate an answer.** Ollama runs Llama 3.2 (3B) locally. The prompt provides the user’s question and the retrieved passages and asks the model to cite the supporting FAQ or say the information is unavailable.
4. **Show the evidence.** Streamlit displays the answer, retrieval method, and all three passages so the user can check what the model received.

## 🧰 Skills I used

| Skill | What it means | How I applied it |
| --- | --- | --- |
| **Python and JSON validation** | Check that input data has the structure the program expects. | I checked required fields and unique FAQ IDs before indexing the passages. |
| **Semantic search with MiniLM and ChromaDB** | An embedding is a numeric representation of text. Comparing embeddings helps find similar ideas when wording differs. | I encoded FAQs and user questions with MiniLM and queried the stored vectors in ChromaDB. |
| **Keyword search with TF-IDF and scikit-learn** | Term frequency–inverse document frequency gives more weight to terms that are frequent in one passage and uncommon across the collection. | I used cosine similarity to rank FAQ passages by their weighted word overlap with the query. |
| **Retrieval-augmented generation (RAG)** | Retrieve relevant text and give it to a language model as context for its answer. | I used the same prompt and local Llama model for both retrieval methods, then checked whether the answers followed the supplied FAQs. |
| **Evaluation and error analysis** | Measure whether search found the expected evidence and whether generation used it correctly. | I measured Hit@1 and Hit@3 in Jupyter, then manually rated answers for completeness and checked refusals on questions with missing information. |
| **Streamlit prototyping** | Turn a Python workflow into an interactive web app. | I built a chat interface with a retrieval selector and an expandable panel showing the passages behind each answer. |

## 📊 Evaluation results

I tested both methods on **20 questions**. Sixteen had a labeled FAQ and four asked for information the dataset did not contain. **Hit@1** means the labeled FAQ ranked first. **Hit@3** means it appeared anywhere in the three retrieved passages.

| Recorded result | MiniLM | TF-IDF |
| --- | ---: | ---: |
| Hit@1 | 12/16 (75%) | 5/16 (31.25%) |
| Hit@3 | 14/16 (87.5%) | 8/16 (50%) |
| Complete answers | 4/16 | 4/16 |
| Partial answers | 5/16 | 4/16 |
| Failed answers | 7/16 | 8/16 |
| Appropriate refusals on unanswerable questions | 4/4 | 4/4 |

## 🧪 What I learned

- **Evaluate retrieval and generation separately.** MiniLM found the expected FAQ in the top three more often. Both methods still produced four complete answers. On the interpreter question, MiniLM retrieved the right policy, but the model said the information was unavailable.
- **Look at what an answer leaves out.** On the refill question, MiniLM found the right FAQ in third place. The answer included how to request a refill and how long review usually takes, but omitted that approval is not guaranteed. I gave it partial credit.
- **Check whether the evaluation captures all useful evidence.** For the video visit question, a related FAQ explained how to request a switch to video, even though the test labeled a different FAQ as the expected match. In a second evaluation, I’d label multiple acceptable FAQs where appropriate and use a larger set of fresh questions.

These results come from a small fictional dataset with manually scored answers.

## ▶️ Run the Streamlit app

1. Clone or download this repository and open the project folder in VS Code.
2. Install [Ollama](https://ollama.com/download) and keep it running.
3. Run these commands from the project folder in a Windows terminal.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ollama pull llama3.2:3b
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

4. Open the **Local URL** from the terminal. Ask the same question with both retrieval methods and expand **View the three retrieved passages** to compare the evidence.

The first MiniLM query downloads the embedding model and builds the local Chroma index. You can start the app without running the notebook.

## 📁 Project files

| File | Purpose |
| --- | --- |
| [app.py](app.py) | Streamlit interface, retrieval, and local answer generation |
| [healthcare_faqs.json](healthcare_faqs.json) | Fictional clinic FAQ dataset |
| [healthcare_faq_chatbot.ipynb](healthcare_faq_chatbot.ipynb) | Retrieval comparison, recorded responses, scoring, and limitations |
| [requirements.txt](requirements.txt) | Python dependencies |

To reproduce the retrieval comparison and review the recorded answers, open the notebook with the project’s Python environment. Set `GENERATE_NEW_ANSWERS = True` to generate a fresh set with Ollama, then score those answers separately.
