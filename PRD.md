---
Version: 0.1.0
Last Updated: 2025-11-18
Status: Draft
Owner: Product and Architecture (User8Ball)
---

# WBL Studio - Product Requirements Document (PRD)

## 1. Overview

WBL Studio is a local workspace organizer for Windows that scans folders, analyzes file structures, and safely applies bulk organization rules. It gives users a clear view of what is on their drives and a controlled way to rename, move, and report on files at scale.

The long term vision is a small, opinionated "file operations brain" that can be driven by automation tools such as Cursor and documented by Pivotal. The core engine exposes a stable domain model and APIs so that new rules, workflows, and interfaces can be added without rewriting the foundation.

Initial scope focuses on single machine, local drives, and interactive use. Over time, WBL Studio can become a general purpose toolkit for media and document cleanup, with both CLI and GUI front ends.

---

## 2. Problem Statement

Modern workstations accumulate large, messy file collections across many drives and folders. Common pain points include:

- Random or opaque file names that carry no meaning
- Mixed file types in "catch all" directories
- No quick way to understand what types of files dominate a given drive
- High friction and risk when performing bulk renames or moves
- No repeatable "rules" for organizing different folders

Existing tools either focus on low level file operations or heavy duty backup and sync. Users need a focused organizer that can:

- Show what exists
- Propose a structured plan
- Apply changes safely with logs and previews

---

## 3. Goals and Objectives

### Primary goals

- Provide a clear, accurate picture of a folder or drive
- Offer human friendly rename and organization rules that can be previewed
- Apply bulk changes safely, with explicit confirmation and logs
- Expose a core engine that tools like Cursor can extend and automate

### Secondary goals

- Create a stable vocabulary and domain model for file organization
- Keep configuration and rules separate from implementation details
- Make it easy to plug in new rules, reports, and visualizations over time
- Encourage experimentation while protecting user data from accidental loss

### Autonomy and exploration goals

- Give Cursor enough structure to:
  - Propose new rule types
  - Add new reports and metrics
  - Refactor internals while keeping the domain model stable
- Give Pivotal clear anchors:
  - System concepts to document
  - Places where future capabilities are expected
  - Known boundaries so that "future ideas" can be recorded safely

---

## 4. Target Users

- Power users who manage large personal archives on local drives
- Developers and technical users who want a programmable file organizer
- Creators with large media libraries that need consistent naming and structure
- Archivists or researchers who need repeatable reports about file inventories

Non target for v1:

- Non technical users who expect a wizard only experience
- Large corporate environments with complex permissions and network shares
- Cloud first workflows that rely on continuous sync across devices

---

## 5. Features and Requirements

### 5.1 MVP feature set

**MVP Theme**  
Scan, understand, and apply basic organization rules with safety and logs.

#### 5.1.1 Directory scanning

- User can select a root path (folder or drive)
- System recursively scans all files and directories under root
- For each file, capture at least:
  - Full path
  - File name
  - Extension
  - Size in bytes
  - Created timestamp
  - Modified timestamp
- Build an in memory `DirectorySnapshot` that:
  - Lists all files
  - Provides summary counts per extension
  - Provides total size and file counts

#### 5.1.2 Reporting and export

- Generate a human readable tree style report for a root path
- Generate a tabular text or CSV report with one row per file
- Generate a simple file type summary:
  - Extension
  - Count
  - Total size
- Allow user to choose an output directory for reports
- Persist reports with timestamps for later comparison

#### 5.1.3 File type visualization

- Use the snapshot data to produce a basic chart such as:
  - Bar chart of count per extension
- Save chart as PNG in the chosen output directory
- Do not require external network access to generate charts

#### 5.1.4 Rule based rename and move (foundation)

- Core concept: `TransformRule` and `TransformPlan`
- System supports at least these rule types in MVP:
  - Rename with city names list
  - Rename with person names list
  - Pattern based rename: `<prefix>_<counter>` with configurable start
  - Normalize extension folder: move files into subfolders by extension
- Flow:
  1. User chooses a root folder and rule type
  2. System builds a `TransformPlan` that maps:
     - Original path
     - Proposed new path
  3. System warns about conflicts such as:
     - Duplicate proposed names
     - Missing target directories
  4. User can export the plan to a text or CSV preview
  5. User can execute the plan, with:
     - Progress feedback
     - Summary and log file

- Required safety:
  - Default to dry run preview before any destructive operation
  - No file deletions in MVP
  - If any error occurs mid operation:
    - Stop remaining operations
    - Log failures and successes
    - Return a clear status to the caller

#### 5.1.5 CLI interface

- Provide a simple CLI entry point such as `wbl` or `wbl-cli`
- Minimum commands:
  - `wbl scan <path> --report-dir <out>`  
  - `wbl types <path> --report-dir <out>`  
  - `wbl plan <path> --rule <rule_name> --dry-run --output <plan_file>`  
  - `wbl apply <plan_file>`
- Commands return non zero exit codes on error
- Commands use structured logging to a `logs/` directory in the project root or a configured location

---

### 5.2 Roadmap features

These are not required for MVP but should influence architecture and naming.

#### 5.2.1 Local GUI

- Implement a simple desktop or local web UI on top of the same engine:
  - Folder picker with scan controls
  - Summary dashboard
  - Rule configuration views
  - Preview table for planned changes
- Use a clean, responsive layout with clear emphasis on safety and visibility

#### 5.2.2 Advanced analysis

- Duplicate detection using content hash
- Large file reports
- Age based reports:
  - Oldest files
  - Files not accessed in a long time if metadata is available
- Time series comparisons between snapshots

#### 5.2.3 Rule engine extensions

- Support user defined rule plugins
  - Simple Python functions that accept a `FileItem` and return a proposed new path
- Allow storing named rule presets per folder or per user
- Potential integration with simple heuristics:
  - For example, "When a folder is mostly images, suggest a media bundle rule"

#### 5.2.4 Integration with developer tools

- Publish a stable Python package
- Provide a simple API for Cursor:
  - Scan a directory and return a snapshot
  - Add new rule types programmatically
  - Run dry run plans and inspect results
- Provide sample `TODO.md` templates that describe how Cursor can evolve components safely

---

## 6. Success Metrics

These are directional product targets, not current measurements.

- Usability
  - A new technical user can scan a folder and generate a report in under 5 minutes
  - A returning user can create and apply a rule based plan without reading code
- Safety
  - Zero destructive operations without an explicit preview step
  - All operations produce a machine readable log
- Extensibility
  - Adding a new rename rule does not require changes to existing commands
  - Pivotal documents the architecture once and it remains valid through multiple rule additions

---

## 7. Constraints and Assumptions

- Target platform for MVP is Windows desktop
- Only local drives are supported in the first release
- No direct support for network shares or cloud storage in MVP
- Python is the primary implementation language for the core engine
- PowerShell scripts may remain as optional utilities, but are not the main API
- No background daemons or services in MVP
- No automatic scheduling of operations in MVP
- All operations are initiated by the user or an external tool such as Cursor

---

## 8. Out of Scope (MVP)

- Automatic deletion of files based on any criteria
- Continuous monitoring or real time sync
- Deep content analysis such as OCR or media tagging
- Complex permission management or multi user roles
- Built in cloud backup or sync
- Cross platform GUI packaging for macOS or Linux

These items can be revisited later, but the initial design should not depend on them.

---

## 9. Open Questions

To be resolved before or during early implementation:

1. Configuration
   - Should configuration live in a file (`wbl_config.json` or YAML) or environment variables, or both
   - How much path specific config is needed for v1

2. Logging and undo
   - Is an explicit "undo" feature required in MVP, or is it sufficient to log original and new paths so users can reverse changes with a helper script
   - Where should logs be stored by default

3. Data volume
   - What is the target performance envelope:
     - Number of files per scan that must be performant for MVP
   - Are there memory constraints that should guide snapshot design

4. GUI direction
   - Should the first GUI be:
     - A Python desktop app
     - A local web app (FastAPI or similar backend, React or Vue frontend)
   - How tightly coupled should the GUI be to the CLI

5. Extensibility model
   - How will third party or "Cursor generated" rules be registered and discovered
   - What versioning approach should be used for rules and reports

6. Security and privacy
   - Are there any folders or patterns that should be excluded by default
   - Should sensitive file types (for example, system files) be ignored or handled specially

---

If you skim this and imagine WBL Studio one year from now, what feels missing or misaligned with where you want this toolkit to grow?
