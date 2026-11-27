# 🎓 AI Tutor Pro

An interactive, modern AI Tutor Chatbot built with **React + Vite** (frontend), **FastAPI** (backend), and the **Google Gemini API**.

---

## ✨ What's New & Upgraded

### 🎨 Modern UI & Experience
- **Responsive Layout**: Clean desktop sidebar with collapsible mobile drawer.
- **Dark / Light Mode**: Seamless theme switching matching system preference or manual toggle.
- **Rich Markdown Rendering**: Headers, bullet lists, blockquotes, bold callouts, tables, and formatted math expressions.
- **Syntax Highlighted Code Blocks**: Code snippets with language labels and a **1-click Copy Code** button.
- **Topic Starter Cards**: One-click quick-start prompts across Science, Math, Programming, Physics, Economics, and Quiz Me.
- **Action Toolbar on AI Messages**:
  - 📋 **Copy response** with visual feedback
  - 🔊 **Read Aloud (TTS)**: Listen to explanations aloud using native browser speech synthesis
- **Interactive Follow-up Pills**:
  - 💡 *Give another example*
  - 🔍 *Make it simpler*
  - 📝 *Quiz me on this*
- **Chat History & Sessions**: Multiple conversation threads stored locally in your browser.
- **Export Chat**: Download any conversation as a `.md` Markdown file.

### 🧠 Tutor Personas & Levels
Customize the AI's teaching methodology from the sidebar:
1. **🌟 Friendly Tutor**: Simple analogies, patient and encouraging explanations.
2. **🧠 Socratic Coach**: Guides you to the answer with leading questions instead of just giving solutions.
3. **🎯 Exam & Quiz Prep**: High-yield facts, core formulas, definitions, and practice checks.
4. **👶 Explain Like I'm 5 (ELI5)**: Bedtime-story comparisons and zero jargon.
5. **💻 Code & Tech Mentor**: Idiomatic code with line-by-line breakdowns and edge-case warnings.

**Target Level**: Switch between *Beginner*, *Mid-Level*, and *Advanced*.

---

## 🚀 How to Run

### 1. Start the Backend (Terminal 1)
```zsh
cd backend
# If using a virtual environment:
source venv/bin/activate 2>/dev/null || true
uvicorn main:app --reload --port 8000
```
Make sure `backend/.env` has your `GEMINI_API_KEY`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```
Backend runs at `http://127.0.0.1:8000`.

### 2. Start the Frontend (Terminal 2)
```zsh
cd frontend
npm run dev
```
Open `http://localhost:5173` in your browser.
