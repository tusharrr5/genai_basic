# 🤖 GenAI Basic

A repository containing generative AI projects and evaluation scripts.

---

## 📁 Repository Contents

### 1. [`ai-tutor/`](./ai-tutor)
An interactive AI Tutor Chatbot built with:
- **Frontend**: React + Vite with modern UI, rich Markdown rendering, syntax-highlighted code blocks, and text-to-speech.
- **Backend**: FastAPI with Google Gemini API integration and multi-turn chat history.

#### Quickstart:
```bash
# Terminal 1: Backend
cd ai-tutor/backend
uvicorn main:app --reload --port 8000

# Terminal 2: Frontend
cd ai-tutor/frontend
npm install
npm run dev
```

---

### 2. [`evaluation.py`](./evaluation.py)
RAG and retrieval evaluation framework implementing:
- **Hit Rate @ K** (`Hit@1`, `Hit@3`, `Hit@5`)
- **Mean Reciprocal Rank (MRR)**
- **Refusal detection**
- **LLM-as-a-judge** (groundedness and correctness evaluation using Gemini)

#### Quickstart:
```bash
python3 evaluation.py
```
Outputs:
```text
Hit@1: 0
Hit@3: 1
Hit@5: 1
```
