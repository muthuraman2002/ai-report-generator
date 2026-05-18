import { create } from 'zustand';

interface SessionState {
  token: string | null;
  activeConversationId: string | null;
  setToken: (token: string | null) => void;
  setActiveConversationId: (id: string | null) => void;
}

export const useSessionStore = create<SessionState>((set) => ({
  token: localStorage.getItem('access_token'),
  activeConversationId: null,
  setToken: (token) => {
    if (token) {
      localStorage.setItem('access_token', token);
    } else {
      localStorage.removeItem('access_token');
    }
    set({ token });
  },
  setActiveConversationId: (id) => set({ activeConversationId: id })
}));
