import React from 'react';
import { useChat } from '../hooks/useChat';
import Settings from './Settings';
import Message from './Message';
import ChatInput from './ChatInput';

const Chat: React.FC = () => {
  const {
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
  } = useChat('/chat_base_agent');

  return (
    <div className="App">
      <Settings
        userId={userId}
        setUserId={setUserId}
        threadId={threadId}
        setThreadId={setThreadId}
      />
      <div className="chat-container">
        <div className="messages">
          {messages.map((msg, index) => (
            <Message key={index} message={msg} />
          ))}
          <div ref={messagesEndRef} />
        </div>
        <ChatInput
          input={input}
          setInput={setInput}
          onSendMessage={sendMessage}
          isLoading={isLoading}
        />
      </div>
    </div>
  );
};

export default Chat;