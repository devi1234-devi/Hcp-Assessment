import React, { useState } from 'react';
import LogInteractionForm from '../components/LogInteractionForm';
import InteractionHistory from '../components/InteractionHistory';

export default function LogInteractionPage() {
  const [activeTab, setActiveTab] = useState('log');

  return (
    <div className="section-scroll">
      <div className="page-header">
        <h1>Log Interaction</h1>
        <p>Record your HCP visit details via structured form or use the AI Chat assistant on the right.</p>
      </div>

      <div className="tabs" style={{ marginBottom: 20 }}>
        <button
          className={`tab ${activeTab === 'log' ? 'active' : ''}`}
          onClick={() => setActiveTab('log')}
        >
          📝 Log New
        </button>
        <button
          className={`tab ${activeTab === 'history' ? 'active' : ''}`}
          onClick={() => setActiveTab('history')}
        >
          🕒 History
        </button>
      </div>

      {activeTab === 'log' ? <LogInteractionForm /> : <InteractionHistory />}
    </div>
  );
}
