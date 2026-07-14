import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { sendChatMessage } from '../../api';
import { setInteractionFromAI } from "./interactionSlice";
import {
    updateForm,
    selectHCP
} from "./interactionSlice";

export const sendMessage = createAsyncThunk(
    "chat/sendMessage",
    async (
        { message, hcp_id, interaction_id, history },
        { dispatch }
    ) => {

        const data = await sendChatMessage({
            message,
            hcp_id,
            interaction_id,
            history,
        });

        if (data.extracted_data) {
            const ai = data.extracted_data;

            if (ai.hcp_id) {
                dispatch(selectHCP(ai.hcp_id));
            }

            dispatch(
                updateForm({
                    topics_discussed: ai.topics_discussed || '',
                    materials_shared: ai.materials_shared || [],
                    samples_distributed: ai.samples_distributed || [],
                    sentiment: ai.sentiment || 'neutral',
                    outcomes: ai.outcomes || '',
                })
            );
        }

        if (data.interaction) {
            dispatch(setInteractionFromAI(data.interaction));
        }

        return data;
    }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [
      {
        role: 'assistant',
        content: 'Log interaction details here (e.g., "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure") or ask for help.',
      },
    ],
    isTyping: false,
    error: null,
  },

  reducers: {
    addUserMessage(state, { payload }) {
      state.messages.push({ role: 'user', content: payload });
    },
    clearChat(state) {
      state.messages = state.messages.slice(0, 1); // keep hint
    },
  },

  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => { state.isTyping = true; state.error = null; })
      .addCase(sendMessage.fulfilled, (state, { payload }) => {
        state.isTyping = false;
        state.messages.push({
          role: 'assistant',
          content: payload.reply,
        });
      })
      .addCase(sendMessage.rejected, (state, { error }) => {
        state.isTyping = false;
        state.error = error.message;
        state.messages.push({
          role: 'assistant',
          content: '⚠️ Something went wrong. Please try again.',
        });
      });
  },
});

export const { addUserMessage, clearChat } = chatSlice.actions;
export default chatSlice.reducer;
