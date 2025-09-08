import React from 'react';
import { useChat } from '../hooks/useChat';
import Settings from './Settings';
import Message from './Message';
import ChatInput from './ChatInput';

const FinalizerChat: React.FC = () => {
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
  } = useChat('/chat_start_questionnaire_finalizer');

  return (
    <div className="App">
      <h2>Complete Your Profile</h2>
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

export default FinalizerChat;