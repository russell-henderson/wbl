import { useState } from 'react';
import './PlanForm.css';

interface PlanFormProps {
  rootPath: string;
  onPlan: (rootPath: string, ruleName: string, ruleOptions: Record<string, unknown>) => void;
  onApply: (rootPath: string, ruleName: string, ruleOptions: Record<string, unknown>) => void;
  isLoading: boolean;
}

export function PlanForm({ rootPath, onPlan, onApply, isLoading }: PlanFormProps) {
  const [ruleName, setRuleName] = useState('pattern');
  const [prefix, setPrefix] = useState('file');
  const [startCounter, setStartCounter] = useState(1);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const ruleOptions: Record<string, unknown> = {};
    if (ruleName === 'pattern') {
      ruleOptions.prefix = prefix;
      ruleOptions.start_counter = startCounter;
    }
    onPlan(rootPath, ruleName, ruleOptions);
  };

  const handleApply = () => {
    const ruleOptions: Record<string, unknown> = {};
    if (ruleName === 'pattern') {
      ruleOptions.prefix = prefix;
      ruleOptions.start_counter = startCounter;
    }
    onApply(rootPath, ruleName, ruleOptions);
  };

  return (
    <form className="plan-form" onSubmit={handleSubmit}>
      <div className="form-group">
        <label htmlFor="rule-name">Rule:</label>
        <select
          id="rule-name"
          value={ruleName}
          onChange={(e) => setRuleName(e.target.value)}
          disabled={isLoading}
        >
          <option value="pattern">Pattern Rename</option>
          <option value="city_names">City Names</option>
          <option value="person_names">Person Names</option>
        </select>
      </div>

      {ruleName === 'pattern' && (
        <>
          <div className="form-group">
            <label htmlFor="prefix">Prefix:</label>
            <input
              id="prefix"
              type="text"
              value={prefix}
              onChange={(e) => setPrefix(e.target.value)}
              placeholder="file"
              disabled={isLoading}
            />
          </div>
          <div className="form-group">
            <label htmlFor="start-counter">Start Counter:</label>
            <input
              id="start-counter"
              type="number"
              value={startCounter}
              onChange={(e) => setStartCounter(parseInt(e.target.value) || 1)}
              min="1"
              disabled={isLoading}
            />
          </div>
        </>
      )}

      <div className="form-actions">
        <button type="submit" disabled={isLoading || !rootPath}>
          {isLoading ? 'Generating Plan...' : 'Generate Plan'}
        </button>
        <button
          type="button"
          onClick={handleApply}
          disabled={isLoading || !rootPath}
          className="apply-button"
        >
          Dry Run Apply
        </button>
      </div>
    </form>
  );
}

