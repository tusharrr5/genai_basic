import { useEffect, useRef, useState, useMemo } from 'react';
import { marked } from 'marked';
import { Send, Trash2, GraduationCap, Copy, Check, Sparkles } from 'lucide-react';

const API_URL = 'http://127.0.0.1:8000/chat';

const WELCOME_MESSAGE = {
  sender: 'ai',
  text: 'Hello! I am your AI Tutor. Ask me any question about any subject, and I will explain it in simple English with clear examples.',
};

// Configure marked for clean GFM rendering
marked.setOptions({
  breaks: true,
  gfm: true,
});

function MarkdownText({ text }) {
  const html = useMemo(() => {
    try {
      return marked.parse(text || '');
    } catch {
      return text;
    }
  }, [text]);

  return (
    <div
      className="markdown-content"
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
}

function App() {
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [copiedIndex, setCopiedIndex] = useState(null);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleSend = async (e) => {
    e.preventDefault();

    const trimmedInput = input.trim();
    if (!trimmedInput || isLoading) return;

    const history = messages
      .slice(1)
      .filter((msg) => !msg.isError)
      .map(({ sender, text }) => ({ sender, text }));

    const userMessage = { sender: 'user', text: trimmedInput };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: trimmedInput,
          history,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Something went wrong on the server.');
      }

      const aiMessage = { sender: 'ai', text: data.reply };
      setMessages((prev) => [...prev, aiMessage]);
    } catch (error) {
      const errorText =
        error.message === 'Failed to fetch'
          ? 'Could not connect to the backend. Make sure the FastAPI server is running on port 8000.'
          : error.message;

      const errorMessage = {
        sender: 'ai',
        text: `Error: ${errorText}`,
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearChat = () => {
    setMessages([WELCOME_MESSAGE]);
    setInput('');
    setIsLoading(false);
  };

  const handleCopy = (text, index) => {
    navigator.clipboard.writeText(text);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  return (
    <div className="app-container">
      <div className="chat-card">
        {/* Header */}
        <header className="chat-header">
          <div className="header-info">
            <div className="header-avatar">
              <GraduationCap size={22} />
              <span className="online-dot" />
            </div>
            <div>
              <h1>AI Tutor Chatbot</h1>
              <p>Learn any topic in simple English</p>
            </div>
          </div>
          <button
            type="button"
            className="clear-btn"
            onClick={handleClearChat}
            disabled={isLoading}
            title="Reset conversation"
          >
            <Trash2 size={15} />
            <span>Clear Chat</span>
          </button>
        </header>

        {/* Message Stream */}
        <div className="chat-messages">
          {messages.map((msg, index) => {
            const isUser = msg.sender === 'user';
            return (
              <div key={index} className={`message-row ${msg.sender}`}>
                <div className={`message-bubble ${msg.isError ? 'error-bubble' : ''}`}>
                  <div className="bubble-header">
                    <span className="sender-label">
                      {isUser ? 'You' : 'AI Tutor'}
                    </span>
                    {!isUser && !msg.isError && (
                      <button
                        className="copy-btn"
                        onClick={() => handleCopy(msg.text, index)}
                        title="Copy answer"
                      >
                        {copiedIndex === index ? (
                          <>
                            <Check size={12} /> Copied
                          </>
                        ) : (
                          <>
                            <Copy size={12} /> Copy
                          </>
                        )}
                      </button>
                    )}
                  </div>

                  {isUser ? (
                    <p className="user-text">{msg.text}</p>
                  ) : (
                    <MarkdownText text={msg.text} />
                  )}
                </div>
              </div>
            );
          })}

          {/* Loading Indicator */}
          {isLoading && (
            <div className="message-row ai">
              <div className="message-bubble loading-bubble">
                <span className="sender-label">AI Tutor</span>
                <div className="thinking-row">
                  <div className="pulse-dots">
                    <span />
                    <span />
                    <span />
                  </div>
                  <p>Thinking...</p>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Form */}
        <form className="chat-input-form" onSubmit={handleSend}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a question (e.g., What is photosynthesis?)..."
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={isLoading || !input.trim()}
            title="Send question"
          >
            <Send size={16} />
            <span>Send</span>
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
