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
    navigate('/start-questionnaire/finalizer-chat', { state: { userId: location.state?.userId } });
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
      <h1>Resume Processing Complete</h1>

      {/* Completeness Overview */}
      <div className="completeness-overview">
        <div className="completeness-item">
          <h3>Overall Profile Completeness</h3>
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${overallCompleteness * 100}%` }}
            ></div>
          </div>
          <span className="percentage">{Math.round(overallCompleteness * 100)}%</span>
          <p className="field-count">{filledFields} of {totalFields} fields filled</p>
        </div>

        <div className="completeness-item">
          <h3>Required Fields Completeness</h3>
          <div className="progress-bar">
            <div
              className={`progress-fill ${allRequiredComplete ? 'complete' : 'incomplete'}`}
              style={{ width: `${requiredCompleteness * 100}%` }}
            ></div>
          </div>
          <span className={`percentage ${allRequiredComplete ? 'complete' : 'incomplete'}`}>
            {Math.round(requiredCompleteness * 100)}%
          </span>
          <p className="field-count">{requiredPresented.length} of {requiredFields.length} required fields filled</p>
        </div>
      </div>

      {/* All Fields Status */}
      <div className="all-fields-status">
        <h3>Profile Information Status</h3>

        <div className="fields-summary">
          <div className="summary-item">
            <span className="summary-label">Total Fields:</span>
            <span className="summary-value">{allFields.total_fields || totalFields}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Extracted:</span>
            <span className="summary-value">{allFields.total_extracted || filledFields}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Missing:</span>
            <span className="summary-value">{allFields.total_missing || (totalFields - filledFields)}</span>
          </div>
        </div>

        {allFields.extracted_fields && allFields.extracted_fields.length > 0 && (
          <div className="extracted-fields">
            <h4>✅ Extracted Information</h4>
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
            <h4>❌ Missing Information</h4>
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
          <h2>✅ All required information extracted successfully!</h2>
          <p>Your profile has all the essential information needed and is ready to use.</p>
          <button onClick={() => navigate('/')}>Continue to Home</button>
        </div>
      ) : (
        <div className="partial-result">
          <h2>⚠️ Partial Information Extracted</h2>

          <div className="extraction-summary">
            <p>Your CV information has been processed. The completeness percentage shows how many fields have been filled out of the total available fields in your profile.</p>
          </div>

          <div className="warning-message">
            <p><strong>Important:</strong> Some required information is missing. You can proceed anyway, but the AI assistant can help you complete the missing required fields for better recommendations.</p>
          </div>

          <div className="options">
            <button onClick={handleProceedAnyway} className="proceed-btn">
              Proceed with Incomplete Profile
            </button>
            <button onClick={handleFinalizeInfo} className="finalize-btn">
              Complete Missing Info with AI Assistant
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResumeProcessingResult;