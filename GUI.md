You are working in the WBL Studio repository.

Context and constraints

1. Core is already implemented:
   - wbl_core.scan.scan_directory is fully working and tested.
   - wbl_core.reports.write_tree_report, write_tabular_report, write_path_list are implemented and tested.
   - wbl_core.charts.write_extension_chart is implemented and tested.
   - wbl_core.rules has CityNameRenameRule, PersonNameRenameRule, PatternRenameRule, ByExtensionFolderRule.
   - Data files data/city_names.txt and data/person_names.txt exist and are used by rules.
   - Domain model types exist in wbl_core.models (FileItem, DirectorySnapshot, SnapshotSummary, ExtensionStats, TransformRule, ProposedChange, TransformPlan, OperationResult, ErrorRecord, Conflict).
   - There are 29 passing tests covering scanning, reports, charts, and rules.

2. Architecture intent:
   - PRD.md and ARCHITECTURE.md define WBL Studio as a local workspace organizer with a wbl_core domain model, a CLI, and a local web GUI.
   - The GUI should be a local web application with a Python backend and a browser based frontend.
   - Backend uses wbl_core as the single source of truth and exposes HTTP endpoints.
   - Frontend talks only to the HTTP API and never touches filesystem directly.

3. Hard constraints:
   - Do not change any existing tests in tests/*. Keep all of them passing.
   - Do not change existing public signatures in wbl_core.*. You may add helper functions if needed but do not break the current API.
   - Keep behavior aligned with PRD.md and ARCHITECTURE.md.
   - Maintain current project layout (src/, src/wbl_core/, cli/, docs/, data/, logs/). Add new folders under a new wbl_gui/ directory.

Goal of this task

Create a minimal runnable local web GUI for WBL Studio that provides a clean end to end slice:

User can:
1) Enter a folder path.
2) Trigger a scan.
3) See summary statistics and a file type chart.
4) Choose a simple rename rule (PatternRenameRule is enough for first pass).
5) Generate a plan summary (how many files, how many conflicts).

Focus on correctness, clear API design, and a clean structure that future iterations can extend.

Part 1: Backend API with FastAPI

1) Dependencies

- Add FastAPI and Uvicorn to the Python project:
  - Update pyproject.toml to include fastapi and uvicorn as dependencies.
  - If needed, add pydantic explicitly (depending on FastAPI version).
- Do not remove any existing dependencies.

2) Backend structure

- Create a new directory:

  wbl_gui/
    backend/
      __init__.py (optional)
      main.py
      api/
        __init__.py
        scan.py
        plan.py
        apply.py
        health.py
      models.py

3) FastAPI application

- In wbl_gui/backend/main.py:
  - Create a FastAPI app instance.
  - Include routers from api.scan, api.plan, api.apply, api.health under a common prefix /api.
  - Add CORS configuration suitable for a local frontend (allow localhost on standard dev ports).
  - Provide a small startup message log.

4) Backend Pydantic models

- In wbl_gui/backend/models.py define Pydantic models that represent trimmed views of core domain objects:

  - FileTypeSummary:
    - extension: str
    - file_count: int
    - total_size_bytes: int

  - ScanSummaryResponse:
    - root_path: str
    - total_files: int
    - total_size_bytes: int
    - by_extension: list[FileTypeSummary]

  - PlanRequest:
    - root_path: str
    - rule_name: str   (for example "pattern", "city_names", "person_names")
    - rule_options: dict[str, Any] = {}   (for simple options like prefix, start index)

  - PlanSummaryResponse:
    - root_path: str
    - rule_name: str
    - total_candidates: int   (how many files considered)
    - proposed_changes: int   (how many ProposedChange instances created)
    - conflict_count: int
    - conflict_types: list[str]   (unique conflict type names)

  - ApplyRequest:
    - root_path: str
    - rule_name: str
    - rule_options: dict[str, Any] = {}
    - dry_run: bool = True

  - ApplyResponse:
    - root_path: str
    - rule_name: str
    - dry_run: bool
    - success_count: int
    - failure_count: int
    - error_messages: list[str]

5) API endpoints

Implement the following endpoints as separate routers under wbl_gui/backend/api:

a) Health endpoint

- File: api/health.py
- Router prefix: /health
- Endpoint: GET /api/health
- Returns a JSON object with:
  - status: "ok"
  - message: "WBL Studio backend is running"
- Simple and used by frontend to verify connectivity.

b) Scan endpoint

- File: api/scan.py
- Router prefix: /scan
- Endpoint: POST /api/scan
- Request body:
  { "root_path": "C:\\path\\to\\folder" }
- Behavior:
  - Validate that root_path exists and is a directory. If not, return HTTP 400 with a clear message.
  - Call wbl_core.scan.scan_directory(root_path).
  - Extract summary.info and extension statistics to populate ScanSummaryResponse.
- Response:
  - ScanSummaryResponse JSON.

c) Plan endpoint

- File: api/plan.py
- Router prefix: /plan
- Endpoint: POST /api/plan
- Request body: PlanRequest JSON.
- Behavior:
  - Validate root_path as in scan endpoint.
  - Call wbl_core.scan.scan_directory(root_path) to get a DirectorySnapshot.
  - Use rule_name and rule_options to select an appropriate TransformRule instance:
    - For v1, support at least:
      - "pattern" -> PatternRenameRule (configure prefix and start from rule_options).
      - "city_names" -> CityNameRenameRule.
      - "person_names" -> PersonNameRenameRule.
  - Call wbl_core.planner.build_plan(snapshot, rule) to obtain a TransformPlan.
  - Derive:
    - total_candidates: number of files considered (for example len(snapshot.files)).
    - proposed_changes: number of ProposedChange objects.
    - conflict_count: len(plan.conflicts).
    - conflict_types: sorted list of distinct conflict.type values.
  - Return PlanSummaryResponse.

- Important: For now, do not persist the plan to disk. This endpoint is summary only.

d) Apply endpoint

- File: api/apply.py
- Router prefix: /apply
- Endpoint: POST /api/apply
- Request body: ApplyRequest JSON.
- Behavior:
  - Same root_path validation as above.
  - For v1, regenerate the plan on the fly:
    - Call scan_directory.
    - Build the rule from rule_name and rule_options.
    - Call build_plan.
  - Call wbl_core.executor.apply_plan(plan, dry_run=request.dry_run).
  - Summarize OperationResult into ApplyResponse:
    - success_count, failure_count.
    - error_messages: for now, collect the first N error messages (for example up to 10) from ErrorRecord entries and join their messages.
- Important: For the first GUI slice, instruct users to use dry_run = true by default and make real apply explicit in the frontend.

6) Logging

- Use wbl_core.logging_utils for logs if it already has helpers.
- At a minimum, log:
  - Incoming requests with root_path and rule_name.
  - Summary of scan (total files).
  - Summary of plan (changes and conflicts).
  - Summary of apply (success and failure counts).

7) Dev run command

- Add a convenient entry in pyproject.toml or a simple script to run the backend with Uvicorn, for example:
  - uvicorn wbl_gui.backend.main:app --reload --port 8001

Part 2: Frontend (React with Vite)

Assume a separate frontend project under wbl_gui/frontend using React and Vite.

1) Scaffolding

- Initialize a Vite React app in:

  wbl_gui/frontend/

- Ensure that the dev server runs on localhost:5173 or similar default.
- Configure a proxy in the Vite dev server so that requests to /api are forwarded to the Python backend at localhost:8001.

2) Frontend structure

- Recommend a simple structure:

  wbl_gui/frontend/src/
    main.tsx or main.jsx
    App.tsx or App.jsx
    api/
      client.ts
    pages/
      ScanPage.tsx
      PlanPage.tsx
    components/
      Layout/
        AppLayout.tsx
      Scan/
        ScanForm.tsx
        ScanSummary.tsx
      Plan/
        PlanForm.tsx
        PlanSummary.tsx

3) API client

- In api/client.ts:
  - Export functions:
    - scan(rootPath: string): Promise<ScanSummaryResponse>
    - plan(rootPath: string, ruleName: string, ruleOptions: Record<string, unknown>): Promise<PlanSummaryResponse>
    - apply(rootPath: string, ruleName: string, ruleOptions: Record<string, unknown>, dryRun: boolean): Promise<ApplyResponse>
  - Base URL should be /api so the Vite proxy can handle routing to the backend.

4) Scan page

- ScanPage responsibilities:
  - Provide a text input for root path.
  - On submit, call api.scan.
  - Show:
    - Total files.
    - Total size (formatted to KB, MB, GB).
    - Top N file type stats (for example top 5 by count).
  - Show basic error message if the backend returns a 400 or 500.

- Implement:
  - ScanForm component:
    - Controlled input for root path.
    - Submit button.
  - ScanSummary component:
    - Accepts ScanSummaryResponse and renders:
      - Cards or simple boxes for total_files and total_size_bytes.
      - A small table listing extension, file_count, total_size_bytes.
    - Optionally show a simple bar chart using a minimal chart library or plain divs.

5) Plan page

- PlanPage responsibilities:
  - Use the last root path from ScanPage (for now, you can store it in a React context or App state).
  - Allow user to select a rule from a dropdown:
    - Pattern rename.
    - City names.
    - Person names.
  - When rule is "pattern", show additional fields for:
    - Prefix (string).
    - Starting index (number).
  - On submit, call api.plan(rootPath, ruleName, ruleOptions).
  - Show:
    - total_candidates.
    - proposed_changes.
    - conflict_count.
    - conflict_types.

- Implement:
  - PlanForm component:
    - Dropdown for ruleName.
    - Conditional inputs for ruleOptions.
    - Submit button.
  - PlanSummary component:
    - Accepts PlanSummaryResponse and renders a summary of proposed changes and conflicts.

6) Optional Apply action for first slice

- In PlanPage, add a secondary button:
  - "Dry run apply" that calls api.apply with dryRun = true.
  - Show ApplyResponse result in PlanSummary or in a small alert area:
    - success_count, failure_count, first error messages.

- Do not enable a non dry run apply button yet, or mark it clearly as destructive and require confirmation dialog.

7) Layout and UX

- Create AppLayout component that provides:
  - A simple header with project name "WBL Studio".
  - A navigation bar or tabs to switch between:
    - Scan
    - Plan
  - Main content area where ScanPage and PlanPage render.

- Keep styling minimal and functional:
  - Use standard CSS or a small utility system. Do not introduce a large CSS framework in this pass.
  - Focus on clarity and readability.

Part 3: Integration and housekeeping

1) Wiring frontend and backend together

- Ensure CORS settings in FastAPI permit requests from the Vite dev origin.
- Configure Vite dev server proxy so that:
  - Requests from frontend to /api/... are proxied to http://localhost:8001/api/...

2) Update TODO.md

- Mark tasks related to initial GUI backend and frontend as completed or in progress.
- If you discover new sub tasks while implementing, add them under:
  - GUI Backend
  - GUI Frontend
  - or Future Ideas and Experiments for non MVP improvements.

3) Test plan

- Add at least a very basic backend test that:
  - Uses FastAPI TestClient to call /api/health and /api/scan on a temporary directory with a few files.
- Manual tests:
  - Start backend and frontend.
  - Use a small test folder with mixed file types.
  - Verify that:
    - ScanPage displays correct counts and extension list.
    - PlanPage can generate a pattern rule plan summary without error.
    - No existing pytest tests fail.

End state for this task

- A developer can:
  - Run the backend server with Uvicorn.
  - Run the frontend dev server with Vite.
  - Open the frontend in a browser.
  - Enter a folder path and see scan results.
  - Choose a rename rule and see a plan summary.
- All existing tests continue to pass and the new backend test(s) pass as well.
