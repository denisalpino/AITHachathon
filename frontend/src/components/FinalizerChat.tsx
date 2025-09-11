import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useChat } from '../hooks/useChat';
import Settings from './Settings';
import Message from './Message';
import ChatInput from './ChatInput';
import Header from './Header';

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
      <Header
        title="Завершите ваш профиль"
        subtitle="Общайтесь с ИИ для заполнения недостающей информации"
      />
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
            <h3>Полнота профиля</h3>

            {completenessData ? (
              <>
                <div className="sidebar-completeness">
                  <div className="completeness-item">
                    <span className="completeness-label">Общий прогресс</span>
                    <div className="progress-bar">
                      <div
                        className="progress-fill"
                        style={{ width: `${completenessData.overallCompleteness * 100}%` }}
                      ></div>
                    </div>
                    <span className="percentage">{Math.round(completenessData.overallCompleteness * 100)}%</span>
                  </div>

                  <div className="completeness-item">
                    <span className="completeness-label">Обязательные поля</span>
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
                  <h4>Статус всех полей</h4>

                  <div className="status-item">
                    <span className="status-label">✅ Извлечено</span>
                    <span className="status-count">{allFieldsData?.total_extracted || 0} / {allFieldsData?.total_fields || 0}</span>
                  </div>

                  <div className="status-item">
                    <span className="status-label">❌ Отсутствует</span>
                    <span className="status-count">{allFieldsData?.total_missing || 0}</span>
                  </div>

                  <div className="status-item">
                    <span className="status-label">🔴 Обязательных отсутствует</span>
                    <span className="status-count">{completenessData?.requiredMissing?.length || 0}</span>
                  </div>

                  {allFieldsData?.extracted_fields && allFieldsData.extracted_fields.length > 0 && (
                    <div className="sidebar-completed">
                      <h5>Извлеченные поля</h5>
                      <div className="scrollable-list">
                        <ul>
                          {allFieldsData.extracted_fields.map((field: any, index: number) => (
                            <li key={index} className="completed-item">
                              ✅ {field.required && <span className="required-tag">[REQ]</span>} {field.field}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  )}
                </div>

                {allFieldsData?.missing_fields && allFieldsData.missing_fields.length > 0 ? (
                   <div className="sidebar-missing">
                     <h4>Отсутствующие поля</h4>
                     <div className="scrollable-list">
                       <ul>
                         {allFieldsData.missing_fields.map((field: any, index: number) => (
                           <li key={index} className="missing-item">
                             ❌ {field.required && <span className="required-tag">[ОБЯЗ]</span>} {field.field}
                           </li>
                         ))}
                       </ul>
                     </div>
                     {completenessData?.requiredMissing?.length === 0 ? (
                       <div className="proceed-section">
                         <p className="missing-note">Все обязательные поля заполнены! Вы можете перейти к главному меню.</p>
                         <button
                           className="proceed-to-main-btn"
                           onClick={() => navigate('/')}
                         >
                           Перейти к главному меню
                         </button>
                       </div>
                     ) : (
                       <p className="missing-note">Заполните обязательные поля, чтобы перейти к главному меню.</p>
                     )}
                   </div>
                 ) : (
                   <div className="sidebar-complete">
                     <h4>🎉 Все поля заполнены!</h4>
                     <p>Ваш профиль готов к использованию в основном приложении.</p>
                     <button
                       className="proceed-to-main-btn"
                       onClick={() => navigate('/')}
                     >
                       Перейти к главному меню
                     </button>
                   </div>
                 )}
              </>
            ) : (
              <div className="sidebar-loading">
                <p>Загрузка данных профиля...</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default FinalizerChat;