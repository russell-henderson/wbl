import type { PlanSummaryResponse, ApplyResponse } from '../../api/client';
import './PlanSummary.css';

interface PlanSummaryProps {
  plan: PlanSummaryResponse | null;
  applyResult: ApplyResponse | null;
}

export function PlanSummary({ plan, applyResult }: PlanSummaryProps) {
  if (!plan && !applyResult) {
    return null;
  }

  return (
    <div className="plan-summary">
      {plan && (
        <>
          <h2>Plan Summary</h2>
          <div className="summary-stats">
            <div className="stat">
              <span className="stat-label">Root Path:</span>
              <span className="stat-value">{plan.root_path}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Rule:</span>
              <span className="stat-value">{plan.rule_name}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Total Candidates:</span>
              <span className="stat-value">{plan.total_candidates.toLocaleString()}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Proposed Changes:</span>
              <span className="stat-value">{plan.proposed_changes.toLocaleString()}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Conflicts:</span>
              <span className="stat-value">{plan.conflict_count}</span>
            </div>
            {plan.conflict_types.length > 0 && (
              <div className="stat">
                <span className="stat-label">Conflict Types:</span>
                <span className="stat-value">{plan.conflict_types.join(', ')}</span>
              </div>
            )}
          </div>
        </>
      )}

      {applyResult && (
        <>
          <h2>Apply Results</h2>
          <div className="summary-stats">
            <div className="stat">
              <span className="stat-label">Mode:</span>
              <span className="stat-value">{applyResult.dry_run ? 'Dry Run' : 'Actual'}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Success Count:</span>
              <span className="stat-value success">{applyResult.success_count.toLocaleString()}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Failure Count:</span>
              <span className="stat-value error">{applyResult.failure_count.toLocaleString()}</span>
            </div>
            {applyResult.error_messages.length > 0 && (
              <div className="error-messages">
                <h3>Errors:</h3>
                <ul>
                  {applyResult.error_messages.map((msg, idx) => (
                    <li key={idx}>{msg}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}

