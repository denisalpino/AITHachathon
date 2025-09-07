import React from 'react';

interface MessageProps {
  message: {
    type: string;
    content: string;
    id: string;
  };
}

const Message: React.FC<MessageProps> = ({ message }) => {
  return (
    <div className={`message ${message.type}`}>
      {message.content}
    </div>
  );
};

export default Message;