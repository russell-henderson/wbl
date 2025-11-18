````markdown
---
Version: 0.1.0
Last Updated: 2025-11-18
Status: Draft
Owner: Architecture and Tooling (User8Ball)
---

# WBL Studio - TASK_LIST for First Run Analysis by Cursor

This file is written for automated agents such as Cursor on the very first run of the WBL Studio repository.

Goal: perform a structured analysis of the current codebase, then construct a `TODO.md` that describes the implementation roadmap for `wbl_core`, the CLI entry point, and the planned local web GUI.

Cursor should follow the checklist in order. Whenever a task includes the directive **"Add item to TODO.md"**, Cursor must create or extend `TODO.md` with a concrete, human readable task under the appropriate section.

---

## 1. Process Overview

- [ ] Read `PRD.md` and `ARCHITECTURE.md` to understand the intended design.
- [ ] Scan the repository to detect existing files such as:
  - PowerShell scripts
  - Python scripts
  - Any existing `src/` or `wbl_core/` structure
- [ ] Compare the actual state with the design in `ARCHITECTURE.md`.
- [ ] Build a `TODO.md` that:
  - Reflects gaps between current code and the target architecture
  - Groups work by logical areas
  - Can be consumed by Cursor in later runs to implement features

---

## 2. Preflight Checks

### 2.1 Files and directories

- [ ] Confirm that the following files are present at repo root or in `docs/`:
  - [ ] `PRD.md`
  - [ ] `ARCHITECTURE.md`
- [ ] If either file is missing:
  - [ ] Add an item to `TODO.md` under **"Documentation"**:
    - "Create or restore missing core doc: `PRD.md` or `ARCHITECTURE.md` based on WBL specification."

- [ ] Check whether a `src/` directory exists.
- [ ] Check whether a `wbl_core/` package already exists anywhere in the tree.
- [ ] Check for legacy scripts:
  - `tree.py`
  - `mass.ps1`
  - `RenameFiles.ps1`
  - `export-directory-structure.ps1`

- [ ] Add item to `TODO.md` under **"Core Setup"**:
  - "Normalize initial project structure so it matches `ARCHITECTURE.md` (create `src/`, `wbl_core/`, `cli/`, `docs/` if missing)."

### 2.2 Python environment assumptions

- [ ] Detect presence of a Python project configuration:
  - `pyproject.toml` or `setup.cfg` or `requirements.txt`
- [ ] If none exist:
  - [ ] Add item to `TODO.md` under **"Core Setup"**:
    - "Introduce Python project metadata file (`pyproject.toml` or `setup.cfg`) for WBL Studio."

---

## 3. Domain Model and wbl_core Analysis

### 3.1 Domain model gap analysis

- [ ] Read `ARCHITECTURE.md` section **"Domain Model (wbl_core)"**.
- [ ] Confirm which of the following types exist in code:
  - `FileItem`
  - `DirectorySnapshot`
  - `SnapshotSummary`
  - `ExtensionStats`
  - `TransformRule` base class
  - `ProposedChange`
  - `TransformPlan`
  - `OperationResult`
  - `ErrorRecord`

- [ ] For each missing type:
  - [ ] Add item to `TODO.md` under **"wbl_core - Domain Model"**:
    - "Define data model type `<TypeName>` in `wbl_core.models` according to ARCHITECTURE.md."

### 3.2 Core modules presence

- [ ] Inspect `src/` or root to see if any of the modules below already exist:
  - `wbl_core/models.py`
  - `wbl_core/scan.py`
  - `wbl_core/rules.py`
  - `wbl_core/planner.py`
  - `wbl_core/executor.py`
  - `wbl_core/reports.py`
  - `wbl_core/charts.py`
  - `wbl_core/config.py`
  - `wbl_core/logging_utils.py`

- [ ] For each missing module:
  - [ ] Add item to `TODO.md` under **"wbl_core - Modules"**:
    - "Create module `<module_name>.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md."

### 3.3 Legacy code integration

- [ ] Locate `tree.py`.
- [ ] Identify logic that:
  - Walks directories
  - Builds file type counts
  - Generates a text report
  - Generates a chart with matplotlib

- [ ] Add items to `TODO.md` under **"Migration and Cleanup"**:
  - "Extract directory scanning logic from `tree.py` into `wbl_core.scan.scan_directory`."
  - "Extract report generation from `tree.py` into `wbl_core.reports.write_tree_report` and `write_tabular_report`."
  - "Extract chart generation from `tree.py` into `wbl_core.charts.write_extension_chart`."
  - "Remove or simplify `tree.py` after extraction, keeping only minimal script that calls wbl_core."

- [ ] Inspect PowerShell scripts to determine whether they should:
  - Remain as external utilities
  - Be ported into Python rules
- [ ] Add items to `TODO.md` under **"Rules and Legacy Scripts"**:
  - "Implement `CityNameRenameRule` in `wbl_core.rules` mirroring `mass.ps1` behavior, but using domain model."
  - "Implement `PersonNameRenameRule` in `wbl_core.rules` mirroring `RenameFiles.ps1` behavior, but using domain model."
  - "Move any hard coded name lists into data files (for example `data/city_names.txt`, `data/person_names.txt`)."

---

## 4. CLI Entry Point Analysis

### 4.1 CLI presence

- [ ] Search repo for a CLI entry script such as:
  - `wbl_cli.py`
  - `cli.py`
  - `__main__.py` for a package

- [ ] If no CLI entry is found:
  - [ ] Add item to `TODO.md` under **"CLI - Scaffolding"**:
    - "Create `cli/wbl_cli.py` that exposes commands `scan`, `types`, `plan`, and `apply` using `argparse` or `typer`."

### 4.2 CLI commands vs architecture

- [ ] Compare existing CLI commands with the planned ones:
  - `wbl scan <path>`
  - `wbl types <path>`
  - `wbl plan <path> --rule <rule_name> --dry-run --output <plan_file>`
  - `wbl apply <plan_file>`

- [ ] For each missing or incomplete command:
  - [ ] Add item to `TODO.md` under **"CLI - Commands"**:
    - "Implement CLI command `<command>` that calls `wbl_core` functions and aligns with `ARCHITECTURE.md`."

### 4.3 Logging and exit codes

- [ ] Check whether existing CLI or scripts:
  - Return meaningful exit codes
  - Write structured logs to a `logs/` directory

- [ ] If not:
  - [ ] Add item to `TODO.md` under **"CLI - Logging and Exit Codes"**:
    - "Wire CLI commands to use `wbl_core.logging_utils` and return non zero exit codes on failure."

---

## 5. GUI Planning (Local Web GUI)

This section is planning only. First run does not need to build the GUI, but it should prepare tasks.

- [ ] Check whether there is any GUI code present:
  - FastAPI or Flask backend
  - React or Vue frontend
- [ ] If none exists:
  - [ ] Add items to `TODO.md` under **"GUI - Backend"**:
    - "Create `wbl_gui/backend/main.py` with FastAPI app that wraps `wbl_core` with endpoints `/scan`, `/plan`, `/apply`."
    - "Define response models that map cleanly to `DirectorySnapshot`, `TransformPlan`, and `OperationResult`."

  - [ ] Add items to `TODO.md` under **"GUI - Frontend"**:
    - "Bootstrap React or Vue app under `wbl_gui/frontend` with a simple layout for Scan, Plan, and Apply views."
    - "Implement basic API client in frontend that talks to local FastAPI backend on `localhost`."

- [ ] If partial GUI exists:
  - [ ] Add items to `TODO.md` under **"GUI - Review and Alignment"**:
    - "Review existing GUI components and align data models with `wbl_core` types defined in `ARCHITECTURE.md`."

---

## 6. Configuration and Data Files

- [ ] Detect a config file:
  - `wbl_config.json` or `wbl_config.yaml`
- [ ] If missing:
  - [ ] Add item to `TODO.md` under **"Core Setup"**:
    - "Create `wbl_config.json` with fields for default root paths, report output directory, and data file locations."

- [ ] Detect any external data files for name lists:
  - `city_names.txt`
  - `person_names.txt`
- [ ] If name lists are still hard coded in scripts:
  - [ ] Add item to `TODO.md` under **"Rules and Data"**:
    - "Extract hard coded name lists from PowerShell and Python scripts into data files under `data/` and load them in `wbl_core.rules`."

---

## 7. Testing and Quality

- [ ] Check whether a test framework is present:
  - `tests/` directory
  - Any `pytest` or `unittest` files
- [ ] If no tests exist:
  - [ ] Add items to `TODO.md` under **"Testing"**:
    - "Set up `pytest` for WBL Studio with `tests/` folder."
    - "Add unit tests for `scan_directory` to confirm it collects correct metadata."
    - "Add unit tests for `TransformRule` implementations such as `CityNameRenameRule` and `PatternRenameRule`."

- [ ] Add item to `TODO.md` under **"Testing"**:
  - "Add integration tests for CLI commands `scan` and `plan` using temporary directories."

---

## 8. Documentation and Developer Experience

- [ ] Inspect `README` or other entry docs:
  - `README.md`
  - `USAGE.md`
- [ ] If missing or outdated:
  - [ ] Add items to `TODO.md` under **"Documentation"**:
    - "Update `README.md` to describe WBL Studio, `wbl_core`, CLI, and planned GUI."
    - "Add `USAGE.md` that shows example CLI commands and sample outputs."

- [ ] Add item to `TODO.md` under **"Developer Experience"**:
  - "Provide a short `CONTRIBUTING.md` that explains how to run tests, how to add new rules, and how Cursor should extend the project safely."

---

## 9. Required Structure for TODO.md

When all earlier sections have been processed, Cursor must either create or update `TODO.md` with at least the following structure:

```markdown
# TODO - WBL Studio

## 1. Core Setup
- [ ] ...

## 2. wbl_core - Domain Model
- [ ] ...

## 3. wbl_core - Modules and Logic
- [ ] ...

## 4. CLI - Scaffolding and Commands
- [ ] ...

## 5. GUI - Backend (Local Web)
- [ ] ...

## 6. GUI - Frontend
- [ ] ...

## 7. Testing
- [ ] ...

## 8. Documentation
- [ ] ...

## 9. Migration and Cleanup
- [ ] ...

## 10. Future Ideas and Experiments
- [ ] ...
````

Final steps for Cursor on first run:

* [ ] Ensure all tasks marked **"Add item to TODO.md"** have corresponding checkboxes in the correct section.
* [ ] Ensure `TODO.md` only contains concrete actionable tasks, not abstract descriptions.
* [ ] Ensure wording in `TODO.md` is aligned with `PRD.md` and `ARCHITECTURE.md` so future tools and humans can follow it without confusion.

```
```
