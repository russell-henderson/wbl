# TODO - WBL Studio

## 1. Core Setup

- [x] Normalize initial project structure so it matches `ARCHITECTURE.md` (create `src/`, `wbl_core/`, `cli/`, `docs/` if missing).
- [x] Introduce Python project metadata file (`pyproject.toml` or `setup.cfg`) for WBL Studio.
- [x] Create `wbl_config.json` with fields for default root paths, report output directory, and data file locations.

## 2. wbl_core - Domain Model

- [x] Define data model type `FileItem` in `wbl_core.models` according to ARCHITECTURE.md.
- [x] Define data model type `DirectorySnapshot` in `wbl_core.models` according to ARCHITECTURE.md.
- [x] Define data model type `SnapshotSummary` in `wbl_core.models` according to ARCHITECTURE.md.
- [x] Define data model type `ExtensionStats` in `wbl_core.models` according to ARCHITECTURE.md.
- [x] Define data model type `TransformRule` base class in `wbl_core.models` according to ARCHITECTURE.md.
- [x] Define data model type `ProposedChange` in `wbl_core.models` according to ARCHITECTURE.md.
- [x] Define data model type `TransformPlan` in `wbl_core.models` according to ARCHITECTURE.md.
- [x] Define data model type `OperationResult` in `wbl_core.models` according to ARCHITECTURE.md.
- [x] Define data model type `ErrorRecord` in `wbl_core.models` according to ARCHITECTURE.md.

## 3. wbl_core - Modules and Logic

- [x] Create module `models.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.
- [x] Create module `scan.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.
- [x] Create module `rules.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.
- [x] Create module `planner.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.
- [x] Create module `executor.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.
- [x] Create module `reports.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.
- [x] Create module `charts.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.
- [x] Create module `config.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.
- [x] Create module `logging_utils.py` with minimal scaffolding and docstrings that match ARCHITECTURE.md.

## 4. CLI - Scaffolding and Commands

- [ ] Create `cli/wbl_cli.py` that exposes commands `scan`, `types`, `plan`, and `apply` using `argparse` or `typer`.
- [ ] Implement CLI command `scan` that calls `wbl_core` functions and aligns with `ARCHITECTURE.md`.
- [ ] Implement CLI command `types` that calls `wbl_core` functions and aligns with `ARCHITECTURE.md`.
- [ ] Implement CLI command `plan` that calls `wbl_core` functions and aligns with `ARCHITECTURE.md`.
- [ ] Implement CLI command `apply` that calls `wbl_core` functions and aligns with `ARCHITECTURE.md`.
- [ ] Wire CLI commands to use `wbl_core.logging_utils` and return non zero exit codes on failure.

## 5. GUI - Backend (Local Web)

- [ ] Create `wbl_gui/backend/main.py` with FastAPI app that wraps `wbl_core` with endpoints `/scan`, `/plan`, `/apply`.
- [ ] Define response models that map cleanly to `DirectorySnapshot`, `TransformPlan`, and `OperationResult`.

## 6. GUI - Frontend

- [ ] Bootstrap React or Vue app under `wbl_gui/frontend` with a simple layout for Scan, Plan, and Apply views.
- [ ] Implement basic API client in frontend that talks to local FastAPI backend on `localhost`.

## 7. Testing

- [x] Set up `pytest` for WBL Studio with `tests/` folder.
- [x] Add unit tests for `scan_directory` to confirm it collects correct metadata.
- [ ] Add unit tests for `TransformRule` implementations such as `CityNameRenameRule` and `PatternRenameRule`.
- [ ] Add integration tests for CLI commands `scan` and `plan` using temporary directories.

## 8. Documentation

- [x] Update `README.md` to describe WBL Studio, `wbl_core`, CLI, and planned GUI.
- [ ] Add `USAGE.md` that shows example CLI commands and sample outputs.
- [ ] Provide a short `CONTRIBUTING.md` that explains how to run tests, how to add new rules, and how Cursor should extend the project safely.

## 9. Migration and Cleanup

- [x] Extract directory scanning logic from `tree.py` into `wbl_core.scan.scan_directory`.
- [x] Extract report generation from `tree.py` into `wbl_core.reports.write_tree_report` and `write_tabular_report`.
- [x] Extract chart generation from `tree.py` into `wbl_core.charts.write_extension_chart`.
- [x] Remove or simplify `tree.py` after extraction, keeping only minimal script that calls wbl_core.
- [x] Implement `CityNameRenameRule` in `wbl_core.rules` mirroring `mass.ps1` behavior, but using domain model.
- [x] Implement `PersonNameRenameRule` in `wbl_core.rules` mirroring `RenameFiles.ps1` behavior, but using domain model.
- [x] Move any hard coded name lists into data files (for example `data/city_names.txt`, `data/person_names.txt`).
- [x] Extract hard coded name lists from PowerShell and Python scripts into data files under `data/` and load them in `wbl_core.rules`.

## 10. Future Ideas and Experiments

- [ ] (Reserved for future enhancements and experiments)

