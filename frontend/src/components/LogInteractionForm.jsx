import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  updateForm, resetForm, submitInteraction,
  loadHCPs, selectHCP, loadInteractions, loadMaterials,
} from '../store/slices/interactionSlice';

const SENTIMENTS = [
  { value: 'positive', label: '😊 Positive', cls: 'active-positive' },
  { value: 'neutral',  label: '😐 Neutral',  cls: 'active-neutral'  },
  { value: 'negative', label: '😟 Negative', cls: 'active-negative' },
];

export default function LogInteractionForm() {
  const dispatch = useDispatch();
  const { hcps, selectedHCPId, form, submitStatus, materials } = useSelector((s) => s.interaction);
  const [materialSearch, setMaterialSearch] = useState('');

  const selectedHCP = hcps.find((h) => h.id === selectedHCPId);

  useEffect(() => {
    dispatch(loadHCPs());
    dispatch(loadMaterials(''));
  }, [dispatch]);

  useEffect(() => {
    if (selectedHCPId) dispatch(loadInteractions(selectedHCPId));
  }, [dispatch, selectedHCPId]);

  useEffect(() => {
    const t = setTimeout(() => dispatch(loadMaterials(materialSearch)), 300);
    return () => clearTimeout(t);
  }, [dispatch, materialSearch]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedHCPId) return;
    await dispatch(submitInteraction({ ...form, hcp_id: selectedHCPId }));
    setTimeout(() => dispatch(resetForm()), 3000);
  };

  const toggleMaterial = (name) => {
    const list = form.materials_shared.includes(name)
      ? form.materials_shared.filter((m) => m !== name)
      : [...form.materials_shared, name];
    dispatch(updateForm({ materials_shared: list }));
  };

  return (
    <div>
      {/* Status alerts */}
      {submitStatus === 'success' && (
        <div className="alert alert-success">
          ✅ <strong>Interaction logged successfully!</strong> The details have been automatically populated based on your input.
        </div>
      )}
      {submitStatus === 'error' && (
        <div className="alert alert-error">
          ⚠️ Failed to log interaction. Please try again.
        </div>
      )}

      <form onSubmit={handleSubmit}>
        {/* HCP Selector */}
        <div className="card hcp-selector-card">
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Healthcare Professional</label>
            <select
              className="form-select"
              value={selectedHCPId || ''}
              onChange={(e) => dispatch(selectHCP(Number(e.target.value) || null))}
              required
            >
              <option value="">Select an HCP...</option>
              {hcps.map((h) => (
                <option key={h.id} value={h.id}>
                  {h.name} — {h.specialty}
                </option>
              ))}
            </select>
          </div>

          {selectedHCP && (
            <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid var(--neutral-100)' }}>
              <div className="hcp-name">{selectedHCP.name}</div>
              <div className="hcp-meta">
                {selectedHCP.specialty} · {selectedHCP.clinic} · {selectedHCP.territory} territory
              </div>
            </div>
          )}
        </div>

        {/* Topics Discussed */}
        <div className="card section-card">
          <div className="section-title">📋 Topics Discussed</div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <textarea
              className="form-textarea"
              placeholder="Product X efficiency, dosage discussions, patient outcomes..."
              value={form.topics_discussed}
              onChange={(e) => dispatch(updateForm({ topics_discussed: e.target.value }))}
              rows={3}
            />
          </div>
        </div>

        {/* Materials Shared */}
        <div className="card section-card">
          <div className="section-title">📎 Materials Shared / Samples Distributed</div>

          <div className="form-group">
            <label className="form-label">Materials Shared</label>
            <input
              className="form-input"
              placeholder="Search materials..."
              value={materialSearch}
              onChange={(e) => setMaterialSearch(e.target.value)}
            />
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginTop: 8 }}>
              {materials.map((m) => (
                <button
                  key={m.id}
                  type="button"
                  onClick={() => toggleMaterial(m.name)}
                  className="btn"
                  style={{
                    padding: '4px 10px',
                    fontSize: 12,
                    background: form.materials_shared.includes(m.name) ? 'var(--primary)' : 'var(--neutral-100)',
                    color: form.materials_shared.includes(m.name) ? '#fff' : 'var(--neutral-600)',
                    border: '1px solid var(--neutral-200)',
                  }}
                >
                  {form.materials_shared.includes(m.name) ? '✓ ' : ''}{m.name}
                </button>
              ))}
            </div>
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">Samples Distributed (comma-separated)</label>
            <input
              className="form-input"
              placeholder="No samples added."
              value={form.samples_distributed.join(', ')}
              onChange={(e) =>
                dispatch(updateForm({
                  samples_distributed: e.target.value.split(',').map((s) => s.trim()).filter(Boolean),
                }))
              }
            />
          </div>
        </div>

        {/* Sentiment */}
        <div className="card section-card">
          <div className="section-title">😊 Observed/Inferred HCP Sentiment</div>
          <div className="sentiment-group">
            {SENTIMENTS.map(({ value, label, cls }) => (
              <button
                key={value}
                type="button"
                className={`sentiment-option ${form.sentiment === value ? cls : ''}`}
                onClick={() => dispatch(updateForm({ sentiment: value }))}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        {/* Outcomes */}
        <div className="card section-card">
          <div className="section-title">🎯 Outcomes</div>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <textarea
              className="form-textarea"
              placeholder="Key outcomes or agreements..."
              value={form.outcomes}
              onChange={(e) => dispatch(updateForm({ outcomes: e.target.value }))}
              rows={3}
            />
          </div>
        </div>

        {/* Submit */}
        <div className="submit-row">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => dispatch(resetForm())}
          >
            Clear
          </button>
          <button
            type="submit"
            className="btn btn-primary"
            disabled={!selectedHCPId || submitStatus === 'loading'}
          >
            {submitStatus === 'loading' ? '⏳ Logging...' : '✅ Log Interaction'}
          </button>
        </div>
      </form>
    </div>
  );
}
