import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const StartQuestionnaire: React.FC = () => {
  const [isUploading, setIsUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [userId, setUserId] = useState<string>('');
  const navigate = useNavigate();

  // Generate user ID on component mount
  useEffect(() => {
    const generateUserId = () => {
      return Math.random().toString(36).substring(2, 15) + Math.random().toString(36).substring(2, 15);
    };
    setUserId(generateUserId());
  }, []);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file && file.type === 'application/pdf') {
      setSelectedFile(file);
    } else {
      alert('Please select a PDF file');
    }
  };

  const handleUpload = async () => {
    if (!selectedFile || !userId) return;

    setIsUploading(true);

    try {
      const apiBaseUrl = (import.meta as any).env?.VITE_API_BASE_URL || 'http://localhost:8000';

      // First, initialize the user
      const initResponse = await fetch(`${apiBaseUrl}/init_user?user_id=${userId}`, {
        method: 'POST',
      });

      if (!initResponse.ok) {
        throw new Error(`User initialization failed with status: ${initResponse.status}`);
      }

      const initResult = await initResponse.json();
      if (!initResult.success) {
        throw new Error(initResult.message || 'User initialization failed');
      }

      // Then, upload the resume with user_id
      const formData = new FormData();
      formData.append('resume', selectedFile);

      const response = await fetch(`${apiBaseUrl}/process_resume?user_id=${userId}`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Upload failed with status: ${response.status}`);
      }

      const result = await response.json();
      console.log('Resume processing result:', result);

      // Check if there's an error in the response
      if (result.error) {
        throw new Error(result.error);
      }

      // Navigate to result page with the processing result and user_id
      navigate('/start-questionnaire/result', { state: { result, userId } });
    } catch (error) {
      console.error('Error uploading resume:', error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error occurred';
      alert(`Error uploading resume: ${errorMessage}`);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="start-questionnaire">
      <h1>Start Questionnaire</h1>
      <div className="options">
        <div className="option">
          <h3>Fill Profile Manually</h3>
          <button disabled>Coming Soon</button>
        </div>
        <div className="option">
          <h3>Upload Resume (PDF)</h3>
          <input
            type="file"
            accept=".pdf"
            onChange={handleFileChange}
            disabled={isUploading}
          />
          <button
            onClick={handleUpload}
            disabled={!selectedFile || isUploading}
          >
            {isUploading ? 'Processing...' : 'Upload Resume'}
          </button>
          {isUploading && <div className="spinner">Processing your resume...</div>}
        </div>
      </div>
    </div>
  );
};

export default StartQuestionnaire;