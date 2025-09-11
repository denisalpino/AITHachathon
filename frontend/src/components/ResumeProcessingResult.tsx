import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import Header from './Header';

const ResumeProcessingResult: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();

  // Get the processing result from navigation state
  const result = location.state?.result;

  if (!result) {
    navigate('/onboarding');
    return null;
  }

  const handleProceedAnyway = () => {
    navigate('/');
  };

  const handleFinalizeInfo = () => {
    navigate('/onboarding/chat', { state: { userId: location.state?.userId } });
  };

  const overallCompleteness = result.overallCompleteness || 0;
  const totalFields = result.totalFields || 0;
  const filledFields = result.filledFields || 0;
  const requiredCompleteness = result.requiredCompleteness || 0;
  const requiredFields = result.requiredFields || [];
  const requiredPresented = result.requiredPresented || [];
  const requiredMissing = result.requiredMissing || [];
  const allRequiredComplete = result.allRequiredComplete || false;
  const allFields = result.allFields || { extracted_fields: [], missing_fields: [], total_fields: 0, total_extracted: 0, total_missing: 0 };

  return (
    <div className="resume-result">
      <Header
        title="Обработка резюме завершена"
        subtitle="Ваш профиль был проанализирован и обработан"
      />

      {/* Completeness Overview */}
      <div className="completeness-overview">
        <div className="completeness-item">
          <h3>Общая полнота профиля</h3>
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${overallCompleteness * 100}%` }}
            ></div>
          </div>
          <span className="percentage">{Math.round(overallCompleteness * 100)}%</span>
          <p className="field-count">{filledFields} из {totalFields} полей заполнено</p>
        </div>

        <div className="completeness-item">
          <h3>Полнота обязательных полей</h3>
          <div className="progress-bar">
            <div
              className={`progress-fill ${allRequiredComplete ? 'complete' : 'incomplete'}`}
              style={{ width: `${requiredCompleteness * 100}%` }}
            ></div>
          </div>
          <span className={`percentage ${allRequiredComplete ? 'complete' : 'incomplete'}`}>
            {Math.round(requiredCompleteness * 100)}%
          </span>
          <p className="field-count">{requiredPresented.length} из {requiredFields.length} обязательных полей заполнено</p>
        </div>
      </div>

      {/* All Fields Status */}
      <div className="all-fields-status">
        <h3>Profile Information Status</h3>

        <div className="fields-summary">
          <div className="summary-item">
            <span className="summary-label">Всего полей:</span>
            <span className="summary-value">{allFields.total_fields || totalFields}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Извлечено:</span>
            <span className="summary-value">{allFields.total_extracted || filledFields}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Отсутствует:</span>
            <span className="summary-value">{allFields.total_missing || (totalFields - filledFields)}</span>
          </div>
        </div>

        {allFields.extracted_fields && allFields.extracted_fields.length > 0 && (
          <div className="extracted-fields">
            <h4>✅ Извлеченная информация</h4>
            <ul>
              {allFields.extracted_fields.map((field: any, index: number) => (
                <li key={index} className={field.required ? 'required-field' : 'optional-field'}>
                  {field.required && <span className="required-tag">[REQUIRED]</span>}
                  <span className="field-name">{field.field}</span>
                  <span className="field-description"> - {field.description}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {allFields.missing_fields && allFields.missing_fields.length > 0 && (
          <div className="missing-fields">
            <h4>❌ Отсутствующая информация</h4>
            <ul>
              {allFields.missing_fields.map((field: any, index: number) => (
                <li key={index} className={field.required ? 'required-field' : 'optional-field'}>
                  {field.required && <span className="required-tag">[REQUIRED]</span>}
                  <span className="field-name">{field.field}</span>
                  <span className="field-description"> - {field.description}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {allRequiredComplete ? (
        <div className="success-message">
          <h2>✅ Вся необходимая информация успешно извлечена!</h2>
          <p>Ваш профиль содержит всю необходимую информацию и готов к использованию.</p>
          <button onClick={() => navigate('/')}>Вернуться на главную</button>
        </div>
      ) : (
        <div className="partial-result">
          <h2>⚠️ Извлечена частичная информация</h2>

          <div className="extraction-summary">
            <p>Информация из вашего резюме была обработана. Процент полноты показывает, сколько полей было заполнено из общего количества доступных полей в вашем профиле.</p>
          </div>

          <div className="warning-message">
            <p><strong>Важно:</strong> Некоторые обязательные данные отсутствуют. Вы можете продолжить, но ИИ-ассистент поможет вам заполнить недостающие обязательные поля для лучших рекомендаций.</p>
          </div>

          <div className="options">
            <button onClick={handleProceedAnyway} className="proceed-btn">
              Продолжить с неполным профилем
            </button>
            <button onClick={handleFinalizeInfo} className="finalize-btn">
              Заполнить недостающую информацию с ИИ-ассистентом
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResumeProcessingResult;