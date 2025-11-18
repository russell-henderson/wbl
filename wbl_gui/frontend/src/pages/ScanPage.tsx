import { useState } from 'react';
import { ScanForm } from '../components/Scan/ScanForm';
import { ScanSummary } from '../components/Scan/ScanSummary';
import { scan, type ScanSummaryResponse } from '../api/client';

interface ScanPageProps {
  onScanComplete: (rootPath: string) => void;
}

export function ScanPage({ onScanComplete }: ScanPageProps) {
  const [summary, setSummary] = useState<ScanSummaryResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleScan = async (rootPath: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const result = await scan(rootPath);
      setSummary(result);
      onScanComplete(rootPath);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to scan directory');
      setSummary(null);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div>
      <h1>Scan Directory</h1>
      <ScanForm onScan={handleScan} isLoading={isLoading} />
      {error && (
        <div style={{ color: 'red', marginBottom: '1rem' }}>
          Error: {error}
        </div>
      )}
      <ScanSummary summary={summary} />
    </div>
  );
}

