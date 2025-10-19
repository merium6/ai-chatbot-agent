'use client';

import { Message } from '@/store/chatStore';
import { User, Bot } from 'lucide-react';
import { useState, useEffect } from 'react';

interface MessageBubbleProps {
  message: Message;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const [isClient, setIsClient] = useState(false);
  const isUser = message.role === 'user';
  const isAssistant = message.role === 'assistant';

  useEffect(() => {
    setIsClient(true);
  }, []);

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`flex items-start space-x-2 max-w-xs lg:max-w-md ${
          isUser ? 'flex-row-reverse space-x-reverse' : ''
        }`}
      >
        {/* Avatar */}
        <div
          className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
            isUser ? 'bg-primary-500' : 'bg-gray-200'
          }`}
        >
          {isUser ? (
            <User className="w-4 h-4 text-white" />
          ) : (
            <Bot className="w-4 h-4 text-gray-600" />
          )}
        </div>

        {/* Message content */}
        <div
          className={`px-4 py-2 rounded-lg ${
            isUser
              ? 'bg-primary-500 text-white'
              : 'bg-white text-gray-900 border border-gray-200'
          }`}
        >
          <div className="text-sm whitespace-pre-wrap break-words">
            {message.content}
          </div>
          {message.timestamp && isClient && (
            <div
              className={`text-xs mt-1 ${
                isUser ? 'text-primary-100' : 'text-gray-500'
              }`}
            >
              {new Date(message.timestamp).toLocaleTimeString()}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
