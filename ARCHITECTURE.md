````markdown
---
Version: 0.1.0
Last Updated: 2025-11-18
Status: Draft
Owner: Architecture (User8Ball)
---

# WBL Studio - Architecture

## 1. System Overview

WBL Studio is built around a small, composable core library called `wbl_core`.  
`wbl_core` provides a domain model and a set of operations for:

- Scanning directories into a structured snapshot
- Generating reports and visualizations from that snapshot
- Planning and applying file system transformations such as renames and moves

Everything else is a thin layer around this core:

- A CLI entry point that maps commands to `wbl_core` functions
- A planned local web GUI that calls the same core engine over HTTP

The goal is that Cursor can safely refactor, extend, or wrap `wbl_core` without changing the core concepts. Pivotal documents those concepts once and tracks how new components use them.

---

## 2. Domain Model (wbl_core)

### 2.1 Core data types

All operations flow through a small set of core types.

#### FileItem

Represents a single file in the filesystem.

Fields (MVP):

- `full_path: str`
- `directory: str`           (parent directory path)
- `name: str`                (file name without directory)
- `extension: str`           (normalized, for example `.jpg`)
- `size_bytes: int`
- `created_at: datetime`
- `modified_at: datetime`

Optional future fields:

- `is_hidden: bool`
- `is_system: bool`

#### DirectorySnapshot

Represents the result of scanning a directory tree.

Fields:

- `root_path: str`
- `files: list[FileItem]`
- `scanned_at: datetime`
- `summary: SnapshotSummary`

Where `SnapshotSummary` is a simple struct:

- `total_files: int`
- `total_size_bytes: int`
- `by_extension: dict[str, ExtensionStats]`

And `ExtensionStats`:

- `extension: str`
- `file_count: int`
- `total_size_bytes: int`

#### TransformRule

Describes the logic for proposing changes to `FileItem` objects.

Abstract interface:

- `name: str`
- `description: str`
- `apply(item: FileItem) -> ProposedChange | None`

Concrete rule implementations for MVP:

- `CityNameRenameRule`
- `PersonNameRenameRule`
- `PatternRenameRule`  
  For example `<prefix>_<counter>`
- `ByExtensionFolderRule`  
  For example moving `.jpg` into `jpg/`

Rules do not touch the filesystem directly. They only propose changes.

#### ProposedChange

Represents a single proposed transformation for one file.

Fields:

- `original_path: str`
- `proposed_path: str`
- `reason: str`   (rule name or short explanation)

#### TransformPlan

Represents a full plan created from applying a rule set to a snapshot.

Fields:

- `root_path: str`
- `generated_at: datetime`
- `rule_name: str`
- `changes: list[ProposedChange]`
- `conflicts: list[Conflict]`

Where `Conflict` is something like:

- `type: str`   (for example `duplicate_name`, `missing_directory`)
- `details: dict`  
  For example original path and conflicting proposed path

A plan can be exported to CSV or JSON and can be handed to CLI or GUI for preview and approval.

#### OperationResult

Represents the outcome of applying a plan to the filesystem.

Fields:

- `plan_metadata: {...}`      (root path, rule name, counts)
- `started_at: datetime`
- `finished_at: datetime`
- `success_count: int`
- `failure_count: int`
- `errors: list[ErrorRecord]`
- `log_path: str`             (path to the detailed log file)

#### ErrorRecord

Minimal details about a failure.

- `original_path: str`
- `proposed_path: str`
- `error_type: str`
- `message: str`

---

### 2.2 Core modules

The `wbl_core` package is expected to have at least these modules:

```text
wbl_core/
  __init__.py
  models.py         # FileItem, DirectorySnapshot, TransformRule, TransformPlan, etc
  scan.py           # directory scanning logic
  rules.py          # rule implementations and registry
  planner.py        # build TransformPlan from snapshot and rules
  executor.py       # apply plans to filesystem
  reports.py        # text and CSV reports
  charts.py         # matplotlib charts
  config.py         # config loading and defaults
  logging_utils.py  # structured logging helpers
````

Responsibility summary:

* `scan.py`

  * Functions like `scan_directory(path: str) -> DirectorySnapshot`
* `rules.py`

  * Base `TransformRule` class
  * Rule implementations
  * Rule registry: lookup by `rule_name`
* `planner.py`

  * Functions like `build_plan(snapshot, rule) -> TransformPlan`
* `executor.py`

  * Functions like `apply_plan(plan) -> OperationResult`
  * Handles dry run mode and actual filesystem operations
* `reports.py`

  * Functions like `write_tree_report(snapshot, output_path)`
  * Functions like `write_tabular_report(snapshot, output_path)`
* `charts.py`

  * Functions like `write_extension_chart(snapshot, output_path)`
* `config.py`

  * Read `wbl_config.json` or similar file for defaults
* `logging_utils.py`

  * Create operation logs in a structured, machine readable form

---

## 3. CLI Entry Point

### 3.1 Executable

The CLI entry point is a thin wrapper on top of `wbl_core`. Working name:

* Module: `wbl_cli.py`
* Installed command: `wbl`

It uses `wbl_core` models and functions and does not contain business logic. Its main jobs are:

* Parse arguments
* Load config
* Call the correct `wbl_core` functions
* Print human friendly summaries
* Exit with appropriate status codes

### 3.2 CLI commands

Planned first set of commands:

1. `wbl scan <path> --report-dir <out>`

   * Calls `scan_directory`
   * Writes tree and tabular reports
   * Returns a success summary

2. `wbl types <path> --report-dir <out>`

   * Calls `scan_directory`
   * Generates extension summary and chart

3. `wbl plan <path> --rule <rule_name> --dry-run --output <plan_file>`

   * Calls `scan_directory`
   * Looks up rule in `rules` registry
   * Builds `TransformPlan`
   * Writes plan to CSV or JSON
   * Prints conflict summary

4. `wbl apply <plan_file>`

   * Loads `TransformPlan` from file
   * Calls `apply_plan`
   * Writes detailed log file
   * Prints success or failure counts

Cursor can safely add new commands by following the same pattern and keeping the business rules in `wbl_core`.

---

## 4. Planned GUI Type

### 4.1 Primary GUI approach

Planned primary GUI: **local web application**.

Structure:

* Backend: Python service (FastAPI or similar) that imports `wbl_core`
* Frontend: React or Vue single page app that runs in the browser

Communication pattern:

* Frontend calls HTTP endpoints on `localhost` such as:

  * `POST /scan`
  * `POST /plan`
  * `POST /apply`
  * `GET /snapshot/:id`
  * `GET /plans/:id`

The GUI communicates only with the backend API. The backend wraps `wbl_core` and never bypasses the domain model.

### 4.2 Reasons for local web choice

* Reuse of your existing React or Vue skills
* Easy evolution from CLI to API to GUI without changing core logic
* Future option: package as desktop using Electron or Tauri while keeping web UI

### 4.3 High level GUI architecture

Initial layout:

```text
wbl_gui/
  backend/
    main.py          # FastAPI app, imports wbl_core
    api/
      scan.py        # /scan endpoints
      plan.py        # /plan endpoints
      apply.py       # /apply endpoints
      reports.py     # download reports and charts
  frontend/
    src/
      components/
      pages/
      api-client/
    public/
```

Backend responsibilities:

* Expose HTTP endpoints that map to `wbl_core` functions
* Persist temporary snapshot and plan identifiers in memory or a simple store
* Serve static frontend assets in a simple development setup

Frontend responsibilities:

* Provide folder selection and scan trigger
* Display snapshot summaries and charts
* Allow creation and preview of plans
* Show logs and results of apply operations

---

## 5. Relationships Between Layers

Short summary of how pieces connect:

* `wbl_core`

  * Owns domain model and all business rules

* CLI (`wbl`)

  * Thin wrapper that converts user input to `wbl_core` calls

* Local web backend

  * Thin HTTP layer around `wbl_core`
  * Provides an API that the GUI can call

* GUI frontend

  * Pure client side application
  * Calls HTTP API only
  * Never manipulates the filesystem directly

Cursor can safely evolve any one of these layers as long as the domain model contract in `wbl_core` stays consistent. Pivotal treats `wbl_core` as the reference source of truth for concepts and flows.

---

## 6. Future Considerations

Not required for MVP, but architecture should leave room for:

* Alternative frontends such as a Qt or Tkinter desktop GUI that also calls `wbl_core`
* Additional backends such as a small REST service for remote access, if security is handled
* Plugin based rule registration, where new rules can be discovered without modifying `rules.py`

These notes are guidance for future refactor work by Cursor and for additional documentation that Pivotal may add once the first version of WBL Studio is in place.

