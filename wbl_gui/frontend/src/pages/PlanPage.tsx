import { useState } from 'react';
import { PlanForm } from '../components/Plan/PlanForm';
import { PlanSummary } from '../components/Plan/PlanSummary';
import { plan, apply, type PlanSummaryResponse, type ApplyResponse } from '../api/client';

interface PlanPageProps {
  rootPath: string;
}

export function PlanPage({ rootPath }: PlanPageProps) {
  const [planResult, setPlanResult] = useState<PlanSummaryResponse | null>(null);
  const [applyResult, setApplyResult] = useState<ApplyResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handlePlan = async (
    rootPath: string,
    ruleName: string,
    ruleOptions: Record<string, unknown>
  ) => {
    setIsLoading(true);
    setError(null);
    setApplyResult(null);
    try {
      const result = await plan(rootPath, ruleName, ruleOptions);
      setPlanResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate plan');
      setPlanResult(null);
    } finally {
      setIsLoading(false);
    }
  };

  const handleApply = async (
    rootPath: string,
    ruleName: string,
    ruleOptions: Record<string, unknown>
  ) => {
    setIsLoading(true);
    setError(null);
    try {
      const result = await apply(rootPath, ruleName, ruleOptions, true);
      setApplyResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to apply plan');
      setApplyResult(null);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div>
      <h1>Create Plan</h1>
      <PlanForm
        rootPath={rootPath}
        onPlan={handlePlan}
        onApply={handleApply}
        isLoading={isLoading}
      />
      {error && (
        <div style={{ color: 'red', marginBottom: '1rem' }}>
          Error: {error}
        </div>
      )}
      <PlanSummary plan={planResult} applyResult={applyResult} />
    </div>
  );
}

