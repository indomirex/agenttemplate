import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import { queryAgent, ingestText, checkHealth } from './api';

import { Send, Database, MessageSquare, ShieldCheck, ShieldAlert, Loader2 } from 'lucide-react';

function App() {
  const [question, setQuestion] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [isQuerying, setIsQuerying] = useState(false);
  const [backendStatus, setBackendStatus] = useState('offline');
  const chatEndRef = useRef(null);

  useEffect(() => {
    const timer = setInterval(async () => {
      try {
        await checkHealth();
        setBackendStatus('online');
      } catch {
        setBackendStatus('offline');
      }
    }, 5000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory]);

  const handleQuery = async () => {
    if (!question.trim()) return;
    const userMsg = { role: 'user', content: question };
    setChatHistory(prev => [...prev, userMsg]);
    setQuestion('');
    setIsQuerying(true);

    try {
      const response = await queryAgent(question);
      const botMsg = { role: 'bot', content: response.answer };
      setChatHistory(prev => [...prev, botMsg]);
    } catch (error) {
      const errorMsg = { role: 'bot', content: `Sorry, I encountered an error: ${error.message}` };
      setChatHistory(prev => [...prev, errorMsg]);
    } finally {
      setIsQuerying(false);
    }
  };

  return (
    <div className="App">
      <header className="hero">
        <h1>Agentic Training Hub</h1>
        <p>Expert Knowledge Base powered by RAG & DeepSeek</p>
        <div className="backend-presence">
          <span className={`status-indicator status-${backendStatus}`}></span>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px', justifyContent: 'center' }}>
            {backendStatus === 'online' ? <ShieldCheck size={14} /> : <ShieldAlert size={14} />}
            Backend: {backendStatus.toUpperCase()}
          </span>
        </div>
      </header>

      <main className="container single-view">
        <section className="card chat-section">
          <h2><MessageSquare size={24} color="#c084fc" /> RAG Knowledge Chat</h2>
          <div className="chat-box">
            {chatHistory.length === 0 && (
              <p style={{ color: 'var(--text-muted)', textAlign: 'center', marginTop: '2rem' }}>
                Ask a question based on your ingested documents.
              </p>
            )}
            {chatHistory.map((msg, idx) => (
              <div key={idx} className={`message ${msg.role}`}>
                {msg.content}
              </div>
            ))}
            {isQuerying && (
                <div className="loading">
                    <Loader2 className="animate-spin" size={16} /> Thinking
                </div>
            )}
            <div ref={chatEndRef} />
          </div>
          <div className="input-group">
            <input
              type="text"
              placeholder="Ask anything about the training data..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleQuery()}
            />
            <button onClick={handleQuery} disabled={isQuerying || !question.trim()}>
              <Send size={18} />
              Send
            </button>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
