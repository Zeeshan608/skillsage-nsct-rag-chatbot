<div align="center">

# 🎓 SkillSage

### An AI assistant for the National Skill Competency Test (NSCT) 2027

Ask questions about the NSCT guidance document and get answers with **page references**.
Anything outside the document is answered from general AI knowledge.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/LLM-Groq-F55036)
![FAISS](https://img.shields.io/badge/Vector%20Search-FAISS-0467DF)
![RAG](https://img.shields.io/badge/Architecture-RAG-7c3aed)

[**🚀 Live Demo**](https://skillsage-nsct-rag-chatbot-804.streamlit.app/) · [**Report a Bug**](https://github.com/Zeeshan608/skillsage-nsct-rag-chatbot/issues)

</div>

---

## 📸 Preview

> Add a screenshot of your app here. Save it as `assets/screenshot.png`, then replace this line with:
> `![SkillSage Screenshot](assets/screenshot.png)`

---

## ✨ Features

- 📘 **Answers from the official guide.** Every NSCT answer is grounded in the 76-page guidance document, with page numbers so you can verify it.
- 🌐 **General knowledge fallback.** Questions outside the NSCT (programming, science, everyday topics) are answered by the LLM.
- 🔎 **Honest "not found" replies.** If the guide doesn't cover something, SkillSage says so instead of inventing details.
- 🏷️ **Source badges.** Each reply is labelled: *NSCT Guide with pages*, *General knowledge*, or *Not found in the guide*.
- 💬 **Conversation memory.** Follow-ups like "tell me more about it" work as expected.
- ⚡ **Fast and lightweight.** Local embeddings (no PyTorch), FAISS search, and Groq inference.
- 🎨 **Clean interface.** Gradient header, chat bubbles, sample questions and a sidebar.

---

## 🧠 How It Works

```mermaid
flowchart TD
    A[User question] --> B[Embed the question]
    B --> C[FAISS similarity search over the NSCT guide]
    C --> D{Relevant passages found?}
    D -- Yes --> E[Groq LLM answers using only those passages]
    D -- No --> H[Groq LLM answers from general knowledge]
    E --> F{Does the guide actually answer it?}
    F -- Yes --> G[Answer with page references]
    F -- No --> H
    H --> I[Answer labelled as general knowledge]
```

1. **Load and chunk.** The PDF is read page by page and split into overlapping chunks of about 1,000 characters, each keeping its page number.
2. **Embed and index.** Chunks are converted to vectors with `BAAI/bge-small-en-v1.5` and stored in a FAISS index.
3. **Retrieve.** The question is embedded and the 6 most similar chunks are fetched.
4. **Generate.** Groq's LLM decides whether the passages really answer the question. If yes, it answers from them and cites pages. If not, the question goes to general knowledge mode.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| LLM | Groq API (`openai/gpt-oss-120b` by default) |
| Embeddings | FastEmbed (`BAAI/bge-small-en-v1.5`) |
| Vector search | FAISS (cosine similarity) |
| PDF parsing | pypdf |
| Text splitting | LangChain Text Splitters |
| Language | Python 3.10+ |

---

## 📁 Project Structure

```
skillsage-nsct-rag-chatbot/
├── app.py                  # Streamlit frontend
├── requirements.txt        # Python dependencies
├── test_chat.py            # Terminal chat for testing the backend
├── .streamlit/
│   └── config.toml         # Theme settings
├── data/
│   └── nsct_guide.pdf      # NSCT 2027 guidance document
├── index_store/            # Saved FAISS index and chunks (auto-generated)
└── src/
    ├── loader.py           # PDF loading and chunking
    ├── vectorstore.py      # Embeddings and FAISS search
    └── rag_chain.py        # RAG pipeline and Groq answering
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or newer
- A free Groq API key from [console.groq.com](https://console.groq.com)

### 1. Clone the repository
```bash
git clone https://github.com/Zeeshan608/skillsage-nsct-rag-chatbot.git
cd skillsage-nsct-rag-chatbot
```

### 2. Create a virtual environment
```bash
python -m venv .venv
```
Activate it:

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your API key
Create a file named `.env` in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the app
```bash
streamlit run app.py
```
The app opens at `http://localhost:8501`.

> On the first run, a small embedding model (about 130 MB) is downloaded once.

---

## ☁️ Deploy on Streamlit Community Cloud

1. Push this repository to GitHub (never commit your `.env` file).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **Create app**, select your repository, the `main` branch, and set the main file to `app.py`.
4. Open **Advanced settings > Secrets** and add:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
5. Click **Deploy**.

---

## ⚙️ Configuration

Settings live at the top of `src/rag_chain.py`:

| Setting | Default | Purpose |
|---|---|---|
| `MODEL` | `openai/gpt-oss-120b` | Groq model used for answers |
| `SCORE_THRESHOLD` | `0.55` | Minimum similarity for a passage to count as relevant |
| `TOP_K` | `6` | Number of passages retrieved per question |
| `MAX_HISTORY` | `6` | Previous messages remembered |

You can change the model without editing code by adding this to your `.env` file or Streamlit secrets:

```env
GROQ_MODEL=your_preferred_groq_model
```

Chunk size (1000) and overlap (150) are set in `src/loader.py`. If you replace the PDF, delete the `index_store/` folder so the index is rebuilt.

---

## 💡 Example Questions

| Question | Answered from |
|---|---|
| What is the structure of the NSCT? | 📘 NSCT Guide |
| How many questions are in Part A? | 📘 NSCT Guide |
| How is the prompt-writing task marked? | 📘 NSCT Guide |
| What are the result bands? | 📘 NSCT Guide |
| What is the registration fee? | 🔎 Not found in the guide |
| What is Python? | 🌐 General knowledge |

---

## ⚠️ Limitations

- Answers are generated by an AI and can contain mistakes. **Always verify important details in the original NSCT document.**
- SkillSage only knows the single guidance document included in `data/`. It is not connected to live NSCT announcements, dates or registration portals.
- General knowledge answers are not checked against the guide.

---

## 🗺️ Roadmap

- [ ] Expandable "View source" section showing the exact passage used
- [ ] Support for uploading additional documents
- [ ] Urdu language support
- [ ] Answer feedback buttons (👍 / 👎)

---

## 👤 Author

**Zeeshan Ahmad**

- GitHub: [@Zeeshan608](https://github.com/Zeeshan608)
- Live app: [skillsage-nsct-rag-chatbot-804.streamlit.app](https://skillsage-nsct-rag-chatbot-804.streamlit.app/)

---

## 📄 Disclaimer

SkillSage is an independent project and is **not an official product** of the Higher Education Commission (HEC) or the NSCT Technical Committee. The NSCT guidance document belongs to its respective authors and organisation.

---

<div align="center">

**Built with ❤️ using Streamlit, Groq and FAISS**

⭐ If you find this project useful, consider giving it a star.

</div>
