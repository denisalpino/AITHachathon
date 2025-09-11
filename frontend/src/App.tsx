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
          <Route path="/onboarding" element={<StartQuestionnaire />} />
          <Route path="/onboarding/result" element={<ResumeProcessingResult />} />
          <Route path="/onboarding/chat" element={<FinalizerChat />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;