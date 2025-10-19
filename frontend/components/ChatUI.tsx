'use client';

import { useState, useRef, useEffect } from 'react';
import { useChatStore } from '@/store/chatStore';
import { MessageBubble } from './MessageBubble';
import { Send, Loader2 } from 'lucide-react';

export function ChatUI() {
  const {
    messages,
    isLoading,
    sendMessage,
    clearMessages,
    sessionId,
    initializeSession,
  } = useChatStore();

  const [inputValue, setInputValue] = useState('');
  const [isClient, setIsClient] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Set client flag to prevent hydration mismatch
  useEffect(() => {
    setIsClient(true);
    if (!sessionId) {
      initializeSession();
    }
  }, [sessionId, initializeSession]);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const message = inputValue.trim();
    setInputValue('');
    await sendMessage(message);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <h1 className="text-xl font-semibold text-gray-900">RAG AI Agent</h1>
          <div className="flex items-center space-x-2">
            <span className="text-sm text-gray-500">
              {isClient && sessionId
                ? `Session: ${sessionId.slice(0, 8)}...`
                : 'Session: Loading...'}
            </span>
            <button
              onClick={clearMessages}
              className="px-3 py-1 text-sm text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-md transition-colors"
            >
              Clear
            </button>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <div className="w-16 h-16 mx-auto mb-4 bg-primary-100 rounded-full flex items-center justify-center">
                <Send className="w-8 h-8 text-primary-500" />
              </div>
              <h2 className="text-xl font-medium text-gray-900 mb-2">
                Welcome to RAG AI Agent
              </h2>
              <p className="text-gray-500">
                Ask me anything! I can help you with questions using my
                knowledge base.
              </p>
            </div>
          </div>
        ) : (
          messages.map((message, index) => (
            <MessageBubble key={index} message={message} />
          ))
        )}

        {/* Loading indicator */}
        {isLoading && (
          <div className="flex justify-start">
            <div className="message-bubble message-assistant">
              <div className="loading-dots">
                <div
                  className="loading-dot"
                  style={{ animationDelay: '0ms' }}
                ></div>
                <div
                  className="loading-dot"
                  style={{ animationDelay: '150ms' }}
                ></div>
                <div
                  className="loading-dot"
                  style={{ animationDelay: '300ms' }}
                ></div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="chat-input">
        <form onSubmit={handleSubmit} className="flex items-center w-full">
          <input
            type="text"
            value={inputValue}
            onChange={e => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message..."
            className="input-field"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!inputValue.trim() || isLoading}
            className="send-button"
          >
            {isLoading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
