# GEMINI.md

This file provides instructional context for Gemini CLI when working in this repository. It complements `CLAUDE.md` and the project's technical specifications.

## Project Overview

`calibrex` is a Python-based CLI tool designed to extract metadata from a Calibre ebook library and store it in structured formats (YAML and CSV). It leverages the `calibredb` command-line utility provided by Calibre to perform the data extraction.

### Core Technologies
- **Language**: Python 3.14+
- **Dependency Management**: `uv`
- **Build System**: `hatchling`
- **Internal Library**: `yklibpy` (provides `AppStore`, `AppConfig`, `Loggerx`, etc.)
- **External Dependency**: Calibre (`calibredb` executable)

### Architecture and Data Flow
- **CLI Dispatcher**: `Clix` (`clix.py`) uses `argparse` to route subcommands.
- **Orchestrator**: `Calibrex` (`calibrex.py`) manages application lifecycle and configuration.
- **Data Model**: `EbookInfo` (`ebookinfo.py`) represents the metadata for a single ebook.
- **Snapshots**: Each run of `list` creates a new snapshot directory containing metadata for configured fields.

### Storage Layout
- **Config Directory**: `%APPDATA%/calibrex` (Windows) or `~/.config/calibrex` (Unix). Contains `config.yaml`.
- **Top Directory**: `%LOCALAPPDATA%/calibrex` (Windows) or `~/.local/share/calibrex` (Unix). Contains `snapshots.yaml` and the `snapshots/` directory.

## Building and Running

### Environment Setup
```bash
# Synchronize dependencies and create virtual environment
uv sync

# Install the project in editable mode
uv pip install -e .
```

### Key Commands
- **Initialization**: `calibrex setup` (Detects `calibredb` and creates initial config).
- **Metadata Extraction**: `calibrex list` (Fetches metadata and creates a new snapshot).
- **Force Extraction**: `calibrex list --force` (Bypasses cache and re-fetches all fields).
- **Maintenance**: `calibrex fix` (Cleans up empty snapshot directories and reconciles the index).

### Validation
```bash
# Linting
uv run ruff check src/

# Type Checking
uv run mypy src/

# Testing (if implemented)
uv run pytest
```

## Development Conventions

### General Guidelines
- **Strict Compliance**: Adhere to `CLAUDE.md` for implementation details and `docs/calibrex-spec.md` for product specifications.
- **Class-Based Design**: Implement functionality as instance or class methods. Avoid standalone functions (except for the `main()` entry point).
- **Library Usage**: Use components from `yklibpy` whenever possible for standard tasks (logging, configuration, file I/O).
- **Type Safety**: Maintain strict type hints. Use `mypy` and `ruff` for verification.
- **File Access**: Only modify files within the defined Config and Top directories.

### Coding Style
- Follow PEP 8 standards.
- Use `Loggerx` for all logging operations.
- Ensure that any new metadata fields are added to `AppConfigx.FIELDS` and the `EbookInfo` model.

### Legacy Support
- Maintain the legacy configuration fallback logic in `Calibrex._load_config_with_legacy_fallback` to ensure a smooth transition from older versions.
