import React from 'react';
import { Link } from 'react-router-dom';

const Home: React.FC = () => {
  return (
    <div className="home">
      <h1>Welcome to the AI Assistant</h1>
      <div className="navigation">
        <Link to="/start-questionnaire">
          <button>Start Questionnaire</button>
        </Link>
        <Link to="/chat">
          <button>Go to Chat</button>
        </Link>
      </div>
    </div>
  );
};

export default Home;