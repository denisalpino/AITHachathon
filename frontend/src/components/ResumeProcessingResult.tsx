import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';

const ResumeProcessingResult: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();

  // Get the processing result from navigation state
  const result = location.state?.result;

  if (!result) {
    navigate('/start-questionnaire');
    return null;
  }

  const handleProceedAnyway = () => {
    navigate('/');
  };

  const handleFinalizeInfo = () => {
    navigate('/start-questionnaire/finalizer-chat');
  };

  return (
    <div className="resume-result">
      <h1>Resume Processing Complete</h1>

      {result.isFull ? (
        <div className="success-message">
          <h2>✅ All information extracted successfully!</h2>
          <p>Your profile is complete and ready to use.</p>
          <button onClick={() => navigate('/')}>Continue to Home</button>
        </div>
      ) : (
        <div className="partial-result">
          <h2>⚠️ Partial Information Extracted</h2>

          <div className="extraction-summary">
            <div className="extracted-info">
              <h3>✅ Successfully extracted:</h3>
              <ul>
                {result.extractedFields.map((field: string, index: number) => (
                  <li key={index}>{field}</li>
                ))}
              </ul>
            </div>

            <div className="missing-info">
              <h3>❌ Missing information:</h3>
              <ul>
                {result.missingFields.map((field: string, index: number) => (
                  <li key={index}>{field}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="warning-message">
            <p><strong>Important:</strong> With incomplete information, some recommendations may not be available or may be less accurate.</p>
          </div>

          <div className="options">
            <button onClick={handleProceedAnyway} className="proceed-btn">
              Proceed Anyway
            </button>
            <button onClick={handleFinalizeInfo} className="finalize-btn">
              Finalize Missing Info with AI Assistant
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResumeProcessingResult;