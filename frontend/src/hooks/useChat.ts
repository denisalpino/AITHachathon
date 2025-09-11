import { useState, useRef, useEffect } from 'react';

interface Message {
  type: string;
  content: string;
  id: string;
}

const generateRandomId = (): string =>
  Math.random().toString(36).substring(2, 15) + Math.random().toString(36).substring(2, 15);

export const useChat = (endpoint: string = '/chat_base_agent') => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [currentMessageId, setCurrentMessageId] = useState<string | null>(null);
  const [userId, setUserId] = useState<string>(generateRandomId());
  const [threadId, setThreadId] = useState<string>(generateRandomId());
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = { type: 'user', content: input, id: Date.now().toString() };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    setCurrentMessageId(null);

    try {
      const apiBaseUrl = (import.meta as any).env?.VITE_API_BASE_URL || 'http://localhost:8000';
      const formData = new FormData();
      formData.append('message', userMessage.content);
      formData.append('thread_id', threadId);
      formData.append('user_id', userId);

      const response = await fetch(`${apiBaseUrl}${endpoint}`, {
        method: 'POST',
        body: formData
      });

      if (!response.body) {
        throw new Error('Response body is null');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.trim()) {
            try {
              const event = JSON.parse(line);
              const message = event.message;

              if (message.type === 'AIMessageChunk') {
                if (message.tool_calls && message.tool_calls.length > 0) {
                  const toolCall = message.tool_calls[0];
                  const toolName = toolCall.name;
                  const toolArgs = JSON.stringify(toolCall.args, null, 2);
                  setMessages(prev => [...prev, { type: 'tool_call', content: `Tool Call: ${toolName}\nArguments: ${toolArgs}`, id: message.id }]);
                } else if (message.content) {
                  // Handle message chunks
                  setMessages(prev => {
                    const existingMessageIndex = prev.findIndex(msg => msg.type === 'ai' && msg.id === message.id);

                    if (existingMessageIndex !== -1) {
                      // Append to existing message
                      const newMessages = [...prev];
                      newMessages[existingMessageIndex] = {
                        ...newMessages[existingMessageIndex],
                        content: newMessages[existingMessageIndex].content + message.content
                      };
                      return newMessages;
                    } else {
                      // Start new message
                      return [...prev, { type: 'ai', content: message.content, id: message.id }];
                    }
                  });

                  // Update currentMessageId if this is a new message
                  if (currentMessageId !== message.id) {
                    setCurrentMessageId(message.id);
                  }

                  // If this is the final chunk, reset state
                  if (message.response_metadata && message.response_metadata.finish_reason) {
                    setCurrentMessageId(null);
                  }
                }
              } else if (message.type === 'ai') {
                // Handle complete AI messages
                setMessages(prev => [...prev, { type: 'ai', content: message.content, id: message.id }]);
              } else if (message.type === 'tool') {
                setMessages(prev => [...prev, { type: 'tool_result', content: `Tool Result: ${message.content}`, id: message.id }]);
              }
            } catch (e) {
              console.error('Error parsing event:', e);
            }
          }
        }
      }
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [...prev, { type: 'error', content: 'Error occurred', id: Date.now().toString() }]);
    } finally {
      setIsLoading(false);
    }
  };

  return {
    messages,
    input,
    setInput,
    isLoading,
    userId,
    setUserId,
    threadId,
    setThreadId,
    sendMessage,
    messagesEndRef
  };
};