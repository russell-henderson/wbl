/**
 * API client for WBL Studio backend.
 */

export interface FileTypeSummary {
  extension: string;
  file_count: number;
  total_size_bytes: number;
}

export interface ScanSummaryResponse {
  root_path: string;
  total_files: number;
  total_size_bytes: number;
  by_extension: FileTypeSummary[];
}

export interface PlanSummaryResponse {
  root_path: string;
  rule_name: string;
  total_candidates: number;
  proposed_changes: number;
  conflict_count: number;
  conflict_types: string[];
}

export interface ApplyResponse {
  root_path: string;
  rule_name: string;
  dry_run: boolean;
  success_count: number;
  failure_count: number;
  error_messages: string[];
}

/**
 * Scan a directory and return summary statistics.
 */
export async function scan(rootPath: string): Promise<ScanSummaryResponse> {
  const response = await fetch('/api/scan', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ root_path: rootPath }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

/**
 * Create a transformation plan for a directory.
 */
export async function plan(
  rootPath: string,
  ruleName: string,
  ruleOptions: Record<string, unknown> = {}
): Promise<PlanSummaryResponse> {
  const response = await fetch('/api/plan', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      root_path: rootPath,
      rule_name: ruleName,
      rule_options: ruleOptions,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

/**
 * Apply a transformation plan to the filesystem.
 */
export async function apply(
  rootPath: string,
  ruleName: string,
  ruleOptions: Record<string, unknown> = {},
  dryRun: boolean = true
): Promise<ApplyResponse> {
  const response = await fetch('/api/apply', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      root_path: rootPath,
      rule_name: ruleName,
      rule_options: ruleOptions,
      dry_run: dryRun,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

