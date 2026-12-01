"""Streamlit interface for the Healthcare FAQ Chatbot final project."""
from pathlib import Path
import hashlib
import json

import chromadb
import ollama
import streamlit as st
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

PROJECT_FOLDER = Path(__file__).resolve().parent
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LANGUAGE_MODEL = "llama3.2:3b"
TOP_K = 3

st.set_page_config(page_title="Healthcare FAQ Chatbot", page_icon="💬")
st.title("Healthcare FAQ Chatbot")


def prepare_documents(faqs):
    ids = [faq["id"] for faq in faqs]
    documents = [
        f"Question: {faq['question']}\nAnswer: {faq['answer']}"
        for faq in faqs
    ]
    metadatas = [
        {"topic": faq["topic"], "source": faq["source"]}
        for faq in faqs
    ]
    return ids, documents, metadatas


@st.cache_resource
def prepare_minilm(faq_json):
    faqs = json.loads(faq_json)
    ids, documents, metadatas = prepare_documents(faqs)
    encoder = SentenceTransformer(EMBEDDING_MODEL)
    faq_hash = hashlib.sha256(faq_json.encode()).hexdigest()
    client = chromadb.PersistentClient(path=str(PROJECT_FOLDER / "chroma_db"))
    collection = client.get_or_create_collection(
        name=f"healthcare_faqs_minilm_{faq_hash[:12]}",
        embedding_function=None,
        metadata={"hnsw:space": "cosine"}
    )
    if collection.count() != len(faqs):
        embeddings = encoder.encode(documents, normalize_embeddings=True)
        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings.tolist()
        )
    return encoder, collection


@st.cache_resource
def prepare_tfidf(faq_json):
    faqs = json.loads(faq_json)
    ids, documents, metadatas = prepare_documents(faqs)
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(documents)
    return vectorizer, matrix, ids, documents, metadatas


def retrieve(question, method, faq_json):
    if not question.strip():
        raise ValueError("Enter a question before searching.")

    if method == "MiniLM":
        encoder, collection = prepare_minilm(faq_json)
        embedding = encoder.encode([question], normalize_embeddings=True)
        return collection.query(
            query_embeddings=embedding.tolist(),
            n_results=min(TOP_K, collection.count()),
            include=["documents", "metadatas", "distances"]
        )

    if method == "TF-IDF":
        vectorizer, matrix, ids, documents, metadatas = prepare_tfidf(faq_json)
        question_vector = vectorizer.transform([question])
        scores = cosine_similarity(question_vector, matrix)[0]
        top_indices = scores.argsort()[::-1][:TOP_K]
        return {
            "ids": [[ids[i] for i in top_indices]],
            "documents": [[documents[i] for i in top_indices]],
            "metadatas": [[metadatas[i] for i in top_indices]]
        }

    raise ValueError("Choose MiniLM or TF-IDF.")


def generate_answer(question, retrieval):
    context = "\n\n".join(
        f"[{faq_id}]\n{passage}"
        for faq_id, passage in zip(
            retrieval["ids"][0], retrieval["documents"][0]
        )
    )
    response = ollama.chat(
        model=LANGUAGE_MODEL,
        messages=[{
            "role": "user",
            "content": (
                f"Reference material:\n{context}\n\n"
                f"USER QUESTION: {question}\n\n"
                "Answer only the USER QUESTION. "
                "The questions inside the reference material are evidence, "
                "not additional questions for you to answer. "
                "Use only facts from the reference material. "
                "If it contains the answer, respond briefly and cite "
                "the supporting FAQ ID in square brackets. "
                "If it does not contain the answer, respond only with: "
                "The FAQs do not provide that information."
            )
        }],
        options={"temperature": 0}
    )
    return response["message"]["content"]


try:
    faq_path = PROJECT_FOLDER / "healthcare_faqs.json"
    faqs = json.loads(faq_path.read_text(encoding="utf-8"))
    required_fields = {"id", "topic", "question", "answer", "source"}
    if not isinstance(faqs, list) or len(faqs) < TOP_K:
        raise ValueError("The FAQ file must contain at least three entries.")
    for faq in faqs:
        if not isinstance(faq, dict) or not required_fields <= faq.keys():
            raise ValueError("Each FAQ needs an ID, topic, question, answer, and source.")
        if not all(isinstance(faq[key], str) and faq[key].strip()
                   for key in required_fields):
            raise ValueError("All FAQ fields must contain text.")
    if len({faq["id"] for faq in faqs}) != len(faqs):
        raise ValueError("FAQ IDs must be unique.")
    faq_json = json.dumps(faqs, sort_keys=True)
except (OSError, ValueError) as error:
    st.error("Could not load the FAQs. Keep healthcare_faqs.json beside app.py.")
    st.caption(str(error))
    st.stop()

st.caption(f"{len(faqs)} fictional clinic FAQs • Class project • Not medical advice")
method = st.sidebar.radio("Retrieval method", ["MiniLM", "TF-IDF"])
st.sidebar.write("Each question retrieves three passages and uses the same Llama model.")
st.sidebar.caption("Questions are independent. Include all the details in each question.")

question = st.chat_input("Ask about appointments, parking, billing, or records")

if question and question.strip():
    exchange = {"question": question, "method": method,
                "faq_hash": hashlib.sha256(faq_json.encode()).hexdigest()}
    try:
        with st.spinner(f"Finding three passages with {method}..."):
            exchange["retrieval"] = retrieve(question, method, faq_json)
    except Exception as error:
        exchange["error"] = (
            "Could not search the FAQs. Check that chromadb, sentence-transformers, "
            "and scikit-learn are installed. MiniLM needs internet on its first run."
        )
        exchange["details"] = str(error)
    else:
        try:
            with st.spinner("Writing an answer with Ollama..."):
                exchange["answer"] = generate_answer(question, exchange["retrieval"])
        except Exception as error:
            exchange["error"] = (
                "The FAQs were retrieved, but no answer could be generated. "
                "Keep Ollama running and install llama3.2:3b with "
                "ollama pull llama3.2:3b."
            )
            exchange["details"] = str(error)
    st.session_state["last_exchange"] = exchange

exchange = st.session_state.get("last_exchange")
if exchange:
    with st.chat_message("user"):
        st.write(exchange["question"])
    with st.chat_message("assistant"):
        st.caption(f"Answer retrieval method: {exchange['method']}")
        if "answer" in exchange:
            st.write(exchange["answer"])
        if "error" in exchange:
            st.error(exchange["error"])
            with st.expander("Error details"):
                st.code(exchange["details"], language=None)
        if "retrieval" in exchange:
            with st.expander("View the three retrieved passages", expanded=True):
                result = exchange["retrieval"]
                for rank, (faq_id, passage, metadata) in enumerate(
                    zip(result["ids"][0], result["documents"][0],
                        result["metadatas"][0]), start=1
                ):
                    st.caption(f"{rank}. {faq_id} — {metadata['source']}")
                    st.write(passage)
