import React, { useState, useEffect, useRef } from 'react';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [botStarted, setBotStarted] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const chatContainerRef = useRef(null);
  const recognitionRef = useRef(null);

  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
    }
  }, [messages]);

  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = false;
      recognitionRef.current.lang = 'en-US';
      
      recognitionRef.current.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setInput(prev => prev + transcript);
        setIsListening(false);
      };
      
      recognitionRef.current.onerror = () => {
        setIsListening(false);
      };
      
      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
    }
  }, []);

  const startListening = () => {
    if (recognitionRef.current && !isListening) {
      setIsListening(true);
      recognitionRef.current.start();
    }
  };

  const stopListening = () => {
    if (recognitionRef.current && isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    }
  };

  const startBot = () => {
    setBotStarted(true);
    setMessages([{
      role: 'bot',
      content: '✅ Bot started successfully! You can now ask me anything about agriculture.',
      timestamp: new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' })
    }]);
  };

  const sendMessage = async () => {
    if (!input.trim() || !botStarted) return;

    const userMessage = {
      role: 'user',
      content: input,
      timestamp: new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' })
    };

    const processingMessage = {
      role: 'system',
      content: '🤖 Processing your question...',
      timestamp: new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' })
    };

    setMessages(prev => [...prev, userMessage, processingMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await fetch('https://api.groq.com/openai/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${process.env.REACT_APP_GROQ_API_KEY || 'your-api-key-here'}`
        },
        body: JSON.stringify({
          "model": "llama-3.3-70b-versatile",
          "messages": [
            { "role": "user", "content": input }
          ]
        })
      });

      const data = await response.json();

      const botResponse = {
        role: 'bot',
        content: data.choices && data.choices[0] && data.choices[0].message 
          ? data.choices[0].message.content 
          : '❌ Invalid API response format.',
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' })
      };

      setMessages(prev => prev.slice(0, -1).concat(botResponse));

    } catch (error) {
      console.error(error);
      const errorResponse = {
        role: 'bot',
        content: '❌ Error calling API endpoint.',
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => prev.slice(0, -1).concat(errorResponse));
    } finally {
      setIsLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  const formatMessage = (content) => {
    return content.split('\n').map((line, i) => {
      if (line.includes('**')) {
        const parts = line.split(/\*\*(.*?)\*\*/g);
        return (
          <div key={i}>
            {parts.map((part, j) => 
              j % 2 === 1 ? <span key={j} className="message-heading-inline">{part}</span> : part
            )}
            {i < content.split('\n').length - 1 && <br />}
          </div>
        );
      }
      if (line.match(/^\* /)) {
        const text = line.replace(/^\* /, '');
        return <div key={i} className="message-bullet">• {text}</div>;
      }
      return (
        <div key={i}>
          {line}
          {i < content.split('\n').length - 1 && <br />}
        </div>
      );
    });
  };

  return (
    <div className="app">
      <div className="navbar">
        <div className="navbar-brand">
          <img src="/AgriChat logo2.png" alt="AGRI-CHAT AI" className="logo" />
        </div>
        <div className="navbar-nav">
          <span className="nav-link">About Bot</span>
          {botStarted ? (
            <span className="status-badge status-online">Online</span>
          ) : (
            <>
              <span className="status-badge status-offline">Offline</span>
              <button onClick={startBot} className="start-btn">Start Bot</button>
            </>
          )}
        </div>
      </div>
      <div className="chat-container" ref={chatContainerRef}>
        {messages.length === 0 && !botStarted ? (
          <div className="welcome-message">
            <div className="message bot-message">
              <strong>Bot:</strong><br />
              👋 Welcome! Here are some examples of what you can ask me:<br /><br />
              • गेहूं का भाव क्या है?<br />
              • Weather in Kanpur<br />
              • PM Kisan Yojana details<br />
              • Rice farming tips<br />
              • Mandi prices today
            </div>
          </div>
        ) : (
          messages.map((msg, index) => (
            <div key={index} className={`message ${msg.role === 'user' ? 'user-message' : 'bot-message'}`}>
              <div className="message-content">
                {formatMessage(msg.content)}
              </div>
            </div>
          ))
        )}
      </div>

      <div className="input-area">
        <div className="input-row">
          <div className="textarea-container">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your question here..."
              disabled={!botStarted}
              onKeyPress={(e) => e.key === 'Enter' && !e.shiftKey && (e.preventDefault(), sendMessage())}
            />
            <button 
              onClick={isListening ? stopListening : startListening}
              disabled={!botStarted}
              className="mic-btn-inside"
            >
              {isListening ? '⏹' : 
                <svg xmlns="http://www.w3.org/2000/svg" height="18px" viewBox="0 -960 960 960" width="18px" fill="currentColor">
                  <path d="M480-400q-50 0-85-35t-35-85v-240q0-50 35-85t85-35q50 0 85 35t35 85v240q0 50-35 85t-85 35Zm0-240Zm-40 520v-123q-104-14-172-93t-68-184h80q0 83 58.5 141.5T480-320q83 0 141.5-58.5T680-520h80q0 105-68 184t-172 93v123h-80Zm40-360q17 0 28.5-11.5T520-520v-240q0-17-11.5-28.5T480-800q-17 0-28.5 11.5T440-760v240q0 17 11.5 28.5T480-480Z"/>
                </svg>
              }
            </button>
          </div>
          <button onClick={sendMessage} disabled={!botStarted || !input.trim() || isLoading} className="send-btn">
            ➤
          </button>
          <button onClick={clearChat}>Clear</button>
        </div>
      </div>
    </div>
  );
}

export default App;