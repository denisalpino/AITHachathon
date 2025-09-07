import React from 'react';

interface SettingsProps {
  userId: string;
  setUserId: (id: string) => void;
  threadId: string;
  setThreadId: (id: string) => void;
}

const Settings: React.FC<SettingsProps> = ({ userId, setUserId, threadId, setThreadId }) => {
  return (
    <div className="settings">
      <div className="setting-group">
        <label>User ID:</label>
        <input
          type="text"
          value={userId}
          onChange={(e) => setUserId(e.target.value)}
          placeholder="Enter user ID"
        />
      </div>
      <div className="setting-group">
        <label>Thread ID:</label>
        <input
          type="text"
          value={threadId}
          onChange={(e) => setThreadId(e.target.value)}
          placeholder="Enter thread ID"
        />
      </div>
    </div>
  );
};

export default Settings;