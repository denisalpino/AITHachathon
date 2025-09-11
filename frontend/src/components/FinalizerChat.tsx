import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useChat } from '../hooks/useChat';
import Settings from './Settings';
import Message from './Message';
import ChatInput from './ChatInput';

interface RequiredField {
  path: string;
  description: string;
  validation: string;
  required: boolean;
}

interface CompletenessData {
  overallCompleteness: number;
  requiredCompleteness: number;
  requiredFields: string[];
  requiredPresented: string[];
  requiredMissing: string[];
  extractedFields?: string[]; // Optional since not used in required fields focus
  missingFields?: string[]; // Optional since not used in required fields focus
}

const FinalizerChat: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const passedUserId = location.state?.userId;
  const [completenessData, setCompletenessData] = useState<CompletenessData | null>(null);
  const [allFieldsData, setAllFieldsData] = useState<any>(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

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
  } = useChat('/chat/onboarding');

  // Set userId from navigation state if available
  useEffect(() => {
    if (passedUserId && passedUserId !== userId) {
      setUserId(passedUserId);
    }
  }, [passedUserId, userId, setUserId]);

  // Fetch completeness data when userId is available
   useEffect(() => {
     const fetchCompletenessData = async () => {
       if (!userId) return;

       try {
         const apiBaseUrl = (import.meta as any).env?.VITE_API_BASE_URL || 'http://localhost:8000';
         const response = await fetch(`${apiBaseUrl}/user/${userId}`);

         if (response.ok) {
           const userData = await response.json();
           if (userData.success && userData.completeness) {
             // Use completeness data from backend
             const completeness = userData.completeness;

             setCompletenessData({
               overallCompleteness: completeness.overall_completeness,
               requiredCompleteness: completeness.required_completeness,
               requiredFields: completeness.required_fields,
               requiredPresented: completeness.required_presented,
               requiredMissing: completeness.required_missing,
               extractedFields: [], // Not needed for required fields focus
               missingFields: [] // Not needed for required fields focus
             });

             // Store all fields data from backend
             if (userData.all_fields) {
               setAllFieldsData(userData.all_fields);
             }
           }
         }
       } catch (error) {
         console.error('Error fetching completeness data:', error);
       }
     };

     fetchCompletenessData();
   }, [userId, refreshTrigger]);

   // Refresh completeness data after messages change
   useEffect(() => {
     if (messages.length > 0) {
       setRefreshTrigger(prev => prev + 1);
     }
   }, [messages.length]);

  return (
    <div className="App">
      <h2>Complete Your Profile</h2>
      <Settings
        userId={userId}
        setUserId={setUserId}
        threadId={threadId}
        setThreadId={setThreadId}
      />
      <div className="chat-with-sidebar">
        {/* Main Chat Area */}
        <div className="chat-main">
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

        {/* Side Panel */}
        <div className="chat-sidebar">
          <div className="sidebar-content">
            <h3>Profile Completeness</h3>

            {completenessData ? (
              <>
                <div className="sidebar-completeness">
                  <div className="completeness-item">
                    <span className="completeness-label">Overall Progress</span>
                    <div className="progress-bar">
                      <div
                        className="progress-fill"
                        style={{ width: `${completenessData.overallCompleteness * 100}%` }}
                      ></div>
                    </div>
                    <span className="percentage">{Math.round(completenessData.overallCompleteness * 100)}%</span>
                  </div>

                  <div className="completeness-item">
                    <span className="completeness-label">Required Fields</span>
                    <div className="progress-bar">
                      <div
                        className={`progress-fill ${completenessData.requiredCompleteness >= 0.8 ? 'complete' : 'incomplete'}`}
                        style={{ width: `${completenessData.requiredCompleteness * 100}%` }}
                      ></div>
                    </div>
                    <span className={`percentage ${completenessData.requiredCompleteness >= 0.8 ? 'complete' : 'incomplete'}`}>
                      {Math.round(completenessData.requiredCompleteness * 100)}%
                    </span>
                  </div>
                </div>

                <div className="sidebar-sections">
                  <h4>All Fields Status</h4>

                  <div className="status-item">
                    <span className="status-label">✅ Extracted</span>
                    <span className="status-count">{allFieldsData?.total_extracted || 0} / {allFieldsData?.total_fields || 0}</span>
                  </div>

                  <div className="status-item">
                    <span className="status-label">❌ Missing</span>
                    <span className="status-count">{allFieldsData?.total_missing || 0}</span>
                  </div>

                  <div className="status-item">
                    <span className="status-label">🔴 Required Missing</span>
                    <span className="status-count">{completenessData?.requiredMissing?.length || 0}</span>
                  </div>

                  {allFieldsData?.extracted_fields && allFieldsData.extracted_fields.length > 0 && (
                    <div className="sidebar-completed">
                      <h5>Extracted Fields</h5>
                      <ul>
                        {allFieldsData.extracted_fields.slice(0, 3).map((field: any, index: number) => (
                          <li key={index} className="completed-item">
                            ✅ {field.required && <span className="required-tag">[REQ]</span>} {field.field}
                          </li>
                        ))}
                        {allFieldsData.extracted_fields.length > 3 && (
                          <li className="completed-item">... and {allFieldsData.extracted_fields.length - 3} more</li>
                        )}
                      </ul>
                    </div>
                  )}
                </div>

                {allFieldsData?.missing_fields && allFieldsData.missing_fields.length > 0 ? (
                  <div className="sidebar-missing">
                    <h4>Missing Fields</h4>
                    <ul>
                      {allFieldsData.missing_fields.slice(0, 5).map((field: any, index: number) => (
                        <li key={index} className="missing-item">
                          ❌ {field.required && <span className="required-tag">[REQ]</span>} {field.field}
                        </li>
                      ))}
                      {allFieldsData.missing_fields.length > 5 && (
                        <li className="missing-item">... and {allFieldsData.missing_fields.length - 5} more</li>
                      )}
                    </ul>
                    <p className="missing-note">Complete required fields to proceed to the main menu.</p>
                  </div>
                ) : (
                  <div className="sidebar-complete">
                    <h4>🎉 All Required Fields Complete!</h4>
                    <p>Your profile is ready for the main application.</p>
                    <button
                      className="proceed-to-main-btn"
                      onClick={() => navigate('/')}
                    >
                      Proceed to Main Menu
                    </button>
                  </div>
                )}
              </>
            ) : (
              <div className="sidebar-loading">
                <p>Loading profile data...</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default FinalizerChat;