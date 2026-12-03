# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Added

### Changed

### Deprecated

### Removed

### Fixed

### Security

[unreleased]: https://github.com/kami-lel/u3d-playledger-md/compare/v1.0.0...dev

## 2026-12-03: Release [1.0.0]

### Added

- Unity package `com.kami-lel.playledger`: record runs, events and samples of a play session into 1 JSON file
- C# API declaring what a report shows: headings, facts, line charts, pies, event tables, run summaries
- session saving to a file named by start time, and browser download in WebGL builds
- `playledger` command: render a session, or a folder of them, into Markdown with Mermaid charts
- session format version 1, the contract between package and command
- recording, report API and report generator guides, with a sample session and its report

[1.0.0]: https://github.com/kami-lel/u3d-playledger-md/releases/tag/v1.0.0
