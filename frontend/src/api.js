import axios from 'axios';

const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
});

// ── HCPs ─────────────────────────────────────────────────────────────
export const fetchHCPs = () => api.get('/api/hcps').then(r => r.data);
export const fetchHCP = (id) => api.get(`/api/hcps/${id}`).then(r => r.data);
export const createHCP = (data) => api.post('/api/hcps', data).then(r => r.data);

// ── Interactions ──────────────────────────────────────────────────────
export const fetchInteractions = (hcpId) =>
  api.get('/api/interactions', { params: { hcp_id: hcpId } }).then(r => r.data);

export const createInteraction = (data) =>
  api.post('/api/interactions', data).then(r => r.data);

export const updateInteraction = (id, data) =>
  api.patch(`/api/interactions/${id}`, data).then(r => r.data);

export const deleteInteraction = (id) =>
  api.delete(`/api/interactions/${id}`);

// ── Follow-ups ────────────────────────────────────────────────────────
export const fetchFollowUps = (hcpId) =>
  api.get('/api/follow-ups', { params: { hcp_id: hcpId } }).then(r => r.data);

export const createFollowUp = (data) =>
  api.post('/api/follow-ups', data).then(r => r.data);

// ── Materials ─────────────────────────────────────────────────────────
export const fetchMaterials = (q) =>
  api.get('/api/materials', { params: { q } }).then(r => r.data);

// ── Chat ──────────────────────────────────────────────────────────────
export const sendChatMessage = (payload) =>
  api.post('/api/chat', payload).then(r => r.data);
