import { useState } from 'react';
import './ScanForm.css';

interface ScanFormProps {
  onScan: (rootPath: string) => void;
  isLoading: boolean;
}

export function ScanForm({ onScan, isLoading }: ScanFormProps) {
  const [rootPath, setRootPath] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (rootPath.trim()) {
      onScan(rootPath.trim());
    }
  };

  return (
    <form className="scan-form" onSubmit={handleSubmit}>
      <div className="form-group">
        <label htmlFor="root-path">Directory Path:</label>
        <input
          id="root-path"
          type="text"
          value={rootPath}
          onChange={(e) => setRootPath(e.target.value)}
          placeholder="C:\\path\\to\\folder"
          disabled={isLoading}
          required
        />
      </div>
      <button type="submit" disabled={isLoading || !rootPath.trim()}>
        {isLoading ? 'Scanning...' : 'Scan Directory'}
      </button>
    </form>
  );
}

