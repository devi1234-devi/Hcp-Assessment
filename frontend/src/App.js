import React from 'react';
import { Provider } from 'react-redux';
import { store } from './store';
import LogInteractionPage from './pages/LogInteractionPage';
import ChatPanel from './components/ChatPanel';
import './styles/global.css';

function App() {
  return (
    <Provider store={store}>
      <div className="app-shell">
        {/* Top nav */}
        <header className="top-nav">
          <span style={{ fontSize: 20 }}>💊</span>
          <span className="brand">PharmaCRM</span>
          <span className="badge">HCP Module</span>
          <div style={{ flex: 1 }} />
          <span style={{ fontSize: 12, color: 'var(--neutral-400)' }}>
            Powered by LangGraph + Groq gemma2-9b-it
          </span>
        </header>

        {/* Split layout: form left / chat right */}
        <div className="main-content">
          <LogInteractionPage />
          <ChatPanel />
        </div>
      </div>
    </Provider>
  );
}

export default App;
