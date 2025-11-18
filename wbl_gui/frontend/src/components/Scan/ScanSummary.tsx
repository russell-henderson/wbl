import type { ScanSummaryResponse } from '../../api/client';
import './ScanSummary.css';

interface ScanSummaryProps {
  summary: ScanSummaryResponse | null;
}

export function ScanSummary({ summary }: ScanSummaryProps) {
  if (!summary) {
    return null;
  }

  const formatBytes = (bytes: number): string => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`;
  };

  // Sort extensions by file count (descending)
  const sortedExtensions = [...summary.by_extension].sort(
    (a, b) => b.file_count - a.file_count
  );

  return (
    <div className="scan-summary">
      <h2>Scan Results</h2>
      <div className="summary-stats">
        <div className="stat">
          <span className="stat-label">Root Path:</span>
          <span className="stat-value">{summary.root_path}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Total Files:</span>
          <span className="stat-value">{summary.total_files.toLocaleString()}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Total Size:</span>
          <span className="stat-value">{formatBytes(summary.total_size_bytes)}</span>
        </div>
      </div>

      <h3>Top File Types</h3>
      <table className="extension-table">
        <thead>
          <tr>
            <th>Extension</th>
            <th>File Count</th>
            <th>Total Size</th>
          </tr>
        </thead>
        <tbody>
          {sortedExtensions.slice(0, 10).map((ext) => (
            <tr key={ext.extension}>
              <td>{ext.extension || '(no extension)'}</td>
              <td>{ext.file_count.toLocaleString()}</td>
              <td>{formatBytes(ext.total_size_bytes)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

