import React from 'react';
import './App.css';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Home from './components/Home';
import Chat from './components/Chat';
import StartQuestionnaire from './components/StartQuestionnaire';
import ResumeProcessingResult from './components/ResumeProcessingResult';
import FinalizerChat from './components/FinalizerChat';

const App: React.FC = () => {
  return (
    <Router>
      <div className="App">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/chat" element={<Chat />} />
          <Route path="/start-questionnaire" element={<StartQuestionnaire />} />
          <Route path="/start-questionnaire/result" element={<ResumeProcessingResult />} />
          <Route path="/start-questionnaire/finalizer-chat" element={<FinalizerChat />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;