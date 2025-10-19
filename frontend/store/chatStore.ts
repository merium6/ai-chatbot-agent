'use client';

import { create } from 'zustand';
// Simple UUID generator for client-side use
const generateUUID = () => {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
    const r = (Math.random() * 16) | 0;
    const v = c === 'x' ? r : (r & 0x3) | 0x8;
    return v.toString(16);
  });
};

export interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

interface ChatState {
  messages: Message[];
  isLoading: boolean;
  sessionId: string;
  sendMessage: (message: string) => Promise<void>;
  clearMessages: () => void;
  addMessage: (message: Omit<Message, 'timestamp'>) => void;
  updateLastMessage: (content: string) => void;
  setLoading: (loading: boolean) => void;
  initializeSession: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  messages: [],
  isLoading: false,
  sessionId: '',

  addMessage: message => {
    const newMessage: Message = {
      ...message,
      timestamp: new Date().toISOString(),
    };
    set(state => ({
      messages: [...state.messages, newMessage],
    }));
  },

  updateLastMessage: content => {
    set(state => {
      const messages = [...state.messages];
      if (
        messages.length > 0 &&
        messages[messages.length - 1].role === 'assistant'
      ) {
        messages[messages.length - 1] = {
          ...messages[messages.length - 1],
          content: messages[messages.length - 1].content + content,
        };
      }
      return { messages };
    });
  },

  setLoading: loading => {
    set({ isLoading: loading });
  },

  sendMessage: async (message: string) => {
    const { addMessage, updateLastMessage, setLoading, sessionId } = get();

    // Add user message
    addMessage({
      role: 'user',
      content: message,
    });

    // Add empty assistant message for streaming
    addMessage({
      role: 'assistant',
      content: '',
    });

    setLoading(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message,
          sessionId,
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('No response body');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6));
              if (data.content) {
                updateLastMessage(data.content);
              }
              if (data.done) {
                setLoading(false);
                break;
              }
            } catch (e) {
              console.error('Error parsing SSE data:', e);
            }
          }
        }
      }
    } catch (error) {
      console.error('Error sending message:', error);
      updateLastMessage(
        `Error: ${error instanceof Error ? error.message : 'Unknown error'}`
      );
      setLoading(false);
    }
  },

  initializeSession: () => {
    set({ sessionId: generateUUID() });
  },

  clearMessages: () => {
    set({
      messages: [],
      sessionId: generateUUID(),
    });
  },
}));
