# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`calibrex` is a Python CLI tool that lists ebooks from a Calibre library. It invokes the `calibredb` CLI to fetch metadata per field, and records results as YAML/CSV snapshots.

## Commands

### Installation and Setup

```bash
uv sync
uv pip install -e .
```

### First-time Configuration

```bash
calibrex setup
```

### Running the Tool

```bash
calibrex list            # fetch metadata (skips if latest snapshot is complete)
calibrex list --force    # always create a new snapshot
calibrex fix             # remove empty snapshot dirs and reconcile snapshots.yaml
calibrex fix --verbose   # same with debug logging
```

### Type Checking and Linting

```bash
uv run ruff check src/
uv run mypy src/
```

There are no tests yet despite `pytest` being listed as a dev dependency.

## Architecture

### Entry Points (`pyproject.toml`)

- `calibrex`: `calibrex.calibrex:main` — main CLI dispatcher

### CLI Flow

`main()` → `Clix` (subcommand router) → `Calibrex.setup()`, `Calibrex.list()`, `Calibrex.fix()`

`Clix` (`clix.py`) builds argparse subcommands: `setup`, `list`, `fix`. Each subcommand dispatches to a classmethod on `Calibrex`.

### Core Components

**`Calibrex`** (`calibrex.py`) — top-level orchestrator (all methods are classmethods)

- `init_appstore()`: initializes `AppStore` (from `yklibpy`) to manage config/DB files and directories
- `_load_config_with_legacy_fallback()`: loads config, falling back to `.yml` if `.yaml` is empty
- `setup` / `list` / `fix`: delegate to the respective `Command*` classes

**`AppConfigx`** (`appconfigx.py`) — extends `yklibpy.AppConfig`

- Constants: `KEY_PROGRAM_CALIBREDB` (`program_calibredb`), `KEY_FIELDS` (`fields`)
- Default `FIELDS`: `[title, authors, tags, timestamp, formats, identifiers, isbn, pubdate, publisher, uuid]`

**`CommandSetup`** (`command_setup.py`) — writes initial config and empty DB files via `AppStore`

**`CommandList`** (`command_list.py`) — main list logic

- Calls `migrate_legacy_snapshots_if_needed()` on each run to move old data from config dir to top dir
- Determines the target snapshot ID: resumes an incomplete snapshot, or creates `max_id + 1`; `--force` always creates `max_id + 1`
- Runs `run_calibredb_list_field()` per field, writes `{field}.yaml`, then `total.csv`, `_progress.yaml`, and updates `snapshots.yaml`

**`CommandFix`** (`command_fix.py`) — maintenance logic

- Removes empty directories under `snapshots/` (keeps the top dir)
- Reconciles `snapshots.yaml` so its numeric keys match the actual `snapshots/{id}` directories

**`calibredb_parse`** (`calibredb_parse.py`) — subprocess and file I/O helpers

- `run_calibredb_list_field(program, field)`: runs `calibredb list -f <field>`, parses `id value` lines into `dict[str, str]`
- `write_field_yaml()` / `write_total_csv()`: write per-field YAML and merged CSV

**`paths`** (`paths.py`) — path resolution and legacy migration

- `get_top_directory()`: returns `%LOCALAPPDATA%/calibrex` (Windows) or `~/.local/share/calibrex`
- `snapshots_yaml_path()` / `snapshots_top_path()`: canonical paths for snapshot files
- `migrate_legacy_snapshots_if_needed()`: one-time migration from old config-dir layout to top-dir layout

**`EbookInfo`** (`ebookinfo.py`) — data model for a single ebook's metadata fields

### Key Behaviors

- A snapshot is "complete" when all `{field}.yaml` files and `total.csv` exist in its directory
- Incomplete snapshots (e.g., from a failed run) are resumed rather than replaced, unless `--force` is given
- `snapshots.yaml` maps snapshot ID → `{timestamp, number_of_records}`; it is reconciled by `fix` against actual directories
- `calibredb -f <field>` output lines have the form `<id>  <value>` with variable whitespace; the header line (`id  field`) is skipped

### Dependencies

- **yklibpy** (`../yklibpy`, editable): provides `AppStore`, `AppConfig`, `Loggerx`, `Timex`, `Command`, `Util`, `Cli`, `Storex`
- **mypy** + **ruff** (dev): `yklibpy.*` imports are set to `follow_imports = "skip"` in `pyproject.toml`

### Directory / File Layout

```
<config dir>          # Windows: %APPDATA%/calibrex  |  Unix: ~/.config/calibrex
  config.yaml         # fields: [...], program_calibredb: <path>

<top dir>             # Windows: %LOCALAPPDATA%/calibrex  |  Unix: ~/.local/share/calibrex
  snapshots.yaml      # {<snapshot_id>: {timestamp, number_of_records}, ...}
  snapshots/
    <snapshot_id>/    # integer, starting at 1
      _progress.yaml  # {per_field: {<field>: {ok, fail}}}
      <field>.yaml    # {<ebook_id>: <value>, ...}
      total.csv       # header: id,<fields...>; rows: ebook id + field values
```

Only create or access the directories and files defined above.

### Coding Conventions

- All logic (outside of `main()`) must be implemented as instance methods or class methods. Do not add standalone module-level functions.
