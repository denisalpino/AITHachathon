import React from 'react';
import './App.css';
import { useChat } from './hooks/useChat';
import Settings from './components/Settings';
import Message from './components/Message';
import ChatInput from './components/ChatInput';

const App: React.FC = () => {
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
  } = useChat();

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
}

export default App;