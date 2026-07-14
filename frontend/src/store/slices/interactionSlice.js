import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import * as api from '../../api';

// ── Thunks ────────────────────────────────────────────────────────────
export const loadHCPs = createAsyncThunk('interaction/loadHCPs', api.fetchHCPs);

export const loadInteractions = createAsyncThunk(
  'interaction/loadInteractions',
  (hcpId) => api.fetchInteractions(hcpId),
);

export const submitInteraction = createAsyncThunk(
  'interaction/submit',
  (data) => api.createInteraction(data),
);

export const patchInteraction = createAsyncThunk(
  'interaction/patch',
  ({ id, data }) => api.updateInteraction(id, data),
);

export const removeInteraction = createAsyncThunk(
  'interaction/remove',
  (id) => api.deleteInteraction(id).then(() => id),
);

export const loadMaterials = createAsyncThunk(
  'interaction/loadMaterials',
  (q) => api.fetchMaterials(q),
);

// ── Slice ─────────────────────────────────────────────────────────────
const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    hcps: [],
    selectedHCPId: null,
    interactions: [],
    materials: [],
    loading: false,
    submitStatus: 'idle',   // idle | loading | success | error
    error: null,
    // Current form state
    form: {
      topics_discussed: '',
      materials_shared: [],
      samples_distributed: [],
      sentiment: 'neutral',
      outcomes: '',
    },
  },

  reducers: {
    selectHCP(state, action) {
      state.selectedHCPId = action.payload;
      state.interactions = [];
    },
    updateForm(state, action) {
      state.form = { ...state.form, ...action.payload };
    },
    resetForm(state) {
      state.form = {
        topics_discussed: '',
        materials_shared: [],
        samples_distributed: [],
        sentiment: 'neutral',
        outcomes: '',
      };
      state.submitStatus = 'idle';
    },
    setInteractionFromAI(state, action) {

    const i = action.payload;

    state.selectedHCPId = i.hcp_id;

    state.form = {

        topics_discussed: i.topics_discussed || "",

        materials_shared: i.materials_shared || [],

        samples_distributed: i.samples_distributed || [],

        sentiment: i.sentiment || "neutral",

        outcomes: i.outcomes || ""

    };

}
  },

  extraReducers: (builder) => {
    // loadHCPs
    builder
      .addCase(loadHCPs.fulfilled, (state, { payload }) => { state.hcps = payload; })

    // loadInteractions
      .addCase(loadInteractions.pending, (state) => { state.loading = true; })
      .addCase(loadInteractions.fulfilled, (state, { payload }) => {
        state.loading = false;
        state.interactions = payload;
      })
      .addCase(loadInteractions.rejected, (state) => { state.loading = false; })

    // submitInteraction
      .addCase(submitInteraction.pending, (state) => { state.submitStatus = 'loading'; })
      .addCase(submitInteraction.fulfilled, (state, { payload }) => {
        state.submitStatus = 'success';
        state.interactions.unshift(payload);
      })
      .addCase(submitInteraction.rejected, (state, { error }) => {
        state.submitStatus = 'error';
        state.error = error.message;
      })

    // patchInteraction
      .addCase(patchInteraction.fulfilled, (state, { payload }) => {
        const idx = state.interactions.findIndex(i => i.id === payload.id);
        if (idx !== -1) state.interactions[idx] = payload;
      })

    // removeInteraction
      .addCase(removeInteraction.fulfilled, (state, { payload: id }) => {
        state.interactions = state.interactions.filter(i => i.id !== id);
      })

    // loadMaterials
      .addCase(loadMaterials.fulfilled, (state, { payload }) => { state.materials = payload; });
  },
});


export const { selectHCP, updateForm,setInteractionFromAI, resetForm } = interactionSlice.actions;
export default interactionSlice.reducer;
