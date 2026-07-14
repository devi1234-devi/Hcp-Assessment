import React, { useRef, useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { addUserMessage, sendMessage } from '../store/slices/chatSlice';

const TypingDots = () => (
  <div className="chat-bubble assistant">
    <div className="typing-dots">
      <span /><span /><span />
    </div>
  </div>
);

export default function ChatPanel() {
  const dispatch = useDispatch();
  const { messages, isTyping } = useSelector((s) => s.chat);
  const selectedHCPId = useSelector((s) => s.interaction.selectedHCPId);
  const [input, setInput] = useState('');
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  const isSuccess = (msg) =>
    msg.role === 'assistant' &&
    (msg.content.includes('logged successfully') ||
     msg.content.includes('✅') ||
     msg.content.includes('success'));

  const handleSend = () => {
    const text = input.trim();
    if (!text || isTyping) return;

    dispatch(addUserMessage(text));
    setInput('');

    const history = messages.map((m) => ({ role: m.role, content: m.content }));
    dispatch(sendMessage({ message: text, hcp_id: selectedHCPId, history }));
  };

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <aside className="chat-panel">
      {/* Header */}
      <div className="chat-header">
        <span className="ai-icon">🤖</span>
        <div>
          <div className="chat-title">AI Assistant</div>
          <div className="chat-subtitle">Log Interaction details here via chat</div>
        </div>
      </div>

      {/* Messages */}
      <div className="chat-messages">
        {messages.map((msg, i) => {
          if (i === 0)
            return <div key={i} className="chat-hint">{msg.content}</div>;

          return (
            <div
              key={i}
              className={`chat-bubble ${msg.role} ${isSuccess(msg) ? 'success' : ''}`}
            >
              {msg.content}
            </div>
          );
        })}

        {isTyping && <TypingDots />}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="chat-input-area">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder='e.g. "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochures"'
          rows={2}
        />
        <button className="send-btn" onClick={handleSend} disabled={!input.trim() || isTyping}>
          ➤
        </button>
      </div>
    </aside>
  );
}
