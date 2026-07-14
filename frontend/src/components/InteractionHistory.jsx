import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { patchInteraction, removeInteraction } from '../store/slices/interactionSlice';
import { format } from 'date-fns';

const SENTIMENT_LABELS = {
  positive: { label: '😊 Positive', cls: 'tag-positive' },
  neutral:  { label: '😐 Neutral',  cls: 'tag-neutral'  },
  negative: { label: '😟 Negative', cls: 'tag-negative' },
};

function EditModal({ interaction, onClose }) {
  const dispatch = useDispatch();
  const [form, setForm] = useState({
    topics_discussed: interaction.topics_discussed || '',
    outcomes: interaction.outcomes || '',
    sentiment: interaction.sentiment || 'neutral',
  });

  const handleSave = async () => {
    await dispatch(patchInteraction({ id: interaction.id, data: form }));
    onClose();
  };

  return (
    <div style={{
      position: 'fixed', inset: 0, background: 'rgba(0,0,0,.4)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000,
    }}>
      <div className="card" style={{ width: 480, padding: 24, maxHeight: '80vh', overflowY: 'auto' }}>
        <h3 style={{ fontWeight: 700, marginBottom: 18, fontSize: 16 }}>
          ✏️ Edit Interaction #{interaction.id}
        </h3>

        <div className="form-group">
          <label className="form-label">Topics Discussed</label>
          <textarea
            className="form-textarea"
            value={form.topics_discussed}
            onChange={(e) => setForm(f => ({ ...f, topics_discussed: e.target.value }))}
            rows={3}
          />
        </div>

        <div className="form-group">
          <label className="form-label">Sentiment</label>
          <select
            className="form-select"
            value={form.sentiment}
            onChange={(e) => setForm(f => ({ ...f, sentiment: e.target.value }))}
          >
            <option value="positive">😊 Positive</option>
            <option value="neutral">😐 Neutral</option>
            <option value="negative">😟 Negative</option>
          </select>
        </div>

        <div className="form-group">
          <label className="form-label">Outcomes</label>
          <textarea
            className="form-textarea"
            value={form.outcomes}
            onChange={(e) => setForm(f => ({ ...f, outcomes: e.target.value }))}
            rows={2}
          />
        </div>

        <div className="submit-row">
          <button className="btn btn-secondary" onClick={onClose}>Cancel</button>
          <button className="btn btn-primary" onClick={handleSave}>Save Changes</button>
        </div>
      </div>
    </div>
  );
}

export default function InteractionHistory() {
  const dispatch = useDispatch();
  const { interactions, loading, selectedHCPId } = useSelector((s) => s.interaction);
  const [editTarget, setEditTarget] = useState(null);

  if (!selectedHCPId) return null;

  if (loading) return (
    <div className="card section-card" style={{ textAlign: 'center', color: 'var(--neutral-400)' }}>
      Loading interactions…
    </div>
  );

  if (!interactions.length) return (
    <div className="card section-card" style={{ textAlign: 'center', color: 'var(--neutral-400)', padding: 32 }}>
      No interactions logged yet. Use the form or chat above to log your first interaction.
    </div>
  );

  return (
    <>
      {editTarget && (
        <EditModal interaction={editTarget} onClose={() => setEditTarget(null)} />
      )}

      <div className="card section-card">
        <div className="section-title">🕒 Past Interactions ({interactions.length})</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {interactions.map((i) => {
            const s = SENTIMENT_LABELS[i.sentiment] || SENTIMENT_LABELS.neutral;
            return (
              <div key={i.id} style={{
                border: '1px solid var(--neutral-200)',
                borderRadius: 'var(--radius-md)',
                padding: 14,
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <span style={{ fontWeight: 600, fontSize: 13 }}>
                      {i.created_at ? format(new Date(i.created_at), 'MMM d, yyyy – h:mm a') : 'N/A'}
                    </span>
                    <span className={`tag ${s.cls}`} style={{ marginLeft: 8 }}>{s.label}</span>
                  </div>
                  <div style={{ display: 'flex', gap: 6 }}>
                    <button className="btn btn-ghost" style={{ fontSize: 11, padding: '4px 8px' }}
                      onClick={() => setEditTarget(i)}>✏️ Edit</button>
                    <button className="btn btn-ghost" style={{ fontSize: 11, padding: '4px 8px', color: 'var(--danger)' }}
                      onClick={() => dispatch(removeInteraction(i.id))}>🗑</button>
                  </div>
                </div>

                {i.ai_summary && (
                  <div style={{
                    marginTop: 8, padding: '8px 10px',
                    background: 'var(--primary-light)', borderRadius: 6,
                    fontSize: 12, color: 'var(--primary)', lineHeight: 1.5,
                  }}>
                    🤖 {i.ai_summary}
                  </div>
                )}

                {i.topics_discussed && (
                  <div style={{ marginTop: 8, fontSize: 12, color: 'var(--neutral-600)' }}>
                    <strong>Topics:</strong> {i.topics_discussed}
                  </div>
                )}

                {i.materials_shared?.length > 0 && (
                  <div style={{ marginTop: 4, fontSize: 12, color: 'var(--neutral-600)' }}>
                    <strong>Materials:</strong> {i.materials_shared.join(', ')}
                  </div>
                )}

                {i.outcomes && (
                  <div style={{ marginTop: 4, fontSize: 12, color: 'var(--neutral-600)' }}>
                    <strong>Outcomes:</strong> {i.outcomes}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </>
  );
}
