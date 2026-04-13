from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, cast

import yaml
from yklibpy.command.command import Command
from yklibpy.common.timex import Timex
from yklibpy.db.appstore import AppStore

from calibrex.appconfigx import AppConfigx
from calibrex.calibredb_parse import CalibredbParser
from calibrex.paths import Paths


class CommandList(Command):
    """`calibredb list -f` でメタデータを取得し、スナップショットを更新する。"""

    def __init__(self, appstore: AppStore) -> None:
        self.appstore = appstore

    def _load_yaml_mapping(self, path: Path) -> dict[str, Any]:
        if not path.exists():
            return {}
        with open(path, "r", encoding="utf-8") as f:
            obj = yaml.safe_load(f) or {}
        if not isinstance(obj, dict):
            raise ValueError(f"YAML root must be a mapping: {path}")
        return cast(dict[str, Any], obj)

    def _save_yaml(self, path: Path, data: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, allow_unicode=True, sort_keys=False)

    def _collect_snapshot_ids(self, snapshots_top: Path) -> list[int]:
        ids: list[int] = []
        if not snapshots_top.is_dir():
            return ids
        for child in snapshots_top.iterdir():
            if child.is_dir() and child.name.isdigit():
                ids.append(int(child.name))
        return sorted(ids)

    def _snapshot_complete(self, snap_dir: Path, fields: list[str]) -> bool:
        if not snap_dir.is_dir():
            return False
        for field in fields:
            if not (snap_dir / f"{field}.yaml").is_file():
                return False
        return (snap_dir / "total.csv").is_file()

    def _load_field_yaml(self, path: Path) -> dict[str, str]:
        data = self._load_yaml_mapping(path)
        return {str(k): str(v) if v is not None else "" for k, v in data.items()}

    def run(self, args: argparse.Namespace) -> None:
        paths = Paths(self.appstore)
        paths.migrate_legacy_snapshots_if_needed()

        cfg = self.appstore.get_file_assoc_from_config(AppConfigx.BASE_NAME_CONFIG) or {}
        program = cfg.get(AppConfigx.KEY_PROGRAM_CALIBREDB)
        if not isinstance(program, str) or not program:
            raise ValueError("program_calibredb が未設定です。`calibrex setup` を先に実行してください。")
        fields_raw = cfg.get(AppConfigx.KEY_FIELDS, AppConfigx.FIELDS)
        if not isinstance(fields_raw, list) or not all(isinstance(x, str) for x in fields_raw):
            raise ValueError("config の fields は文字列の配列である必要があります。")
        fields = cast(list[str], fields_raw)

        snapshots_top = paths.snapshots_top_path()
        snapshots_top.mkdir(parents=True, exist_ok=True)
        snap_yaml_path = paths.snapshots_yaml_path()
        snapshots_state = self._load_yaml_mapping(snap_yaml_path)

        existing_ids = self._collect_snapshot_ids(snapshots_top)
        max_id = max(existing_ids) if existing_ids else 0

        force: bool = bool(getattr(args, "force", False))

        if not force and max_id > 0:
            last_dir = snapshots_top / str(max_id)
            if self._snapshot_complete(last_dir, fields):
                print(
                    f"直前のスナップショット {max_id} は完了済みです。"
                    "再取得するには `calibrex list --force` を指定してください。"
                )
                return

        if force:
            target_id = max_id + 1
        elif max_id > 0 and not self._snapshot_complete(snapshots_top / str(max_id), fields):
            target_id = max_id
        else:
            target_id = max_id + 1

        snap_dir = snapshots_top / str(target_id)
        snap_dir.mkdir(parents=True, exist_ok=True)

        parser = CalibredbParser(program)
        per_field: dict[str, dict[str, str]] = {}
        progress: dict[str, Any] = {"per_field": {}}

        for field in fields:
            yaml_path = snap_dir / f"{field}.yaml"
            if yaml_path.is_file() and not force:
                per_field[field] = self._load_field_yaml(yaml_path)
                progress["per_field"][field] = {"ok": len(per_field[field]), "fail": 0}
                continue
            try:
                mapping = parser.run_list_field(field)
                per_field[field] = mapping
                parser.write_field_yaml(yaml_path, mapping)
                progress["per_field"][field] = {"ok": len(mapping), "fail": 0}
            except Exception as exc:
                progress["per_field"][field] = {"ok": 0, "fail": 1, "error": str(exc)}
                raise

        total_csv = snap_dir / "total.csv"
        parser.write_total_csv(total_csv, fields, per_field)

        all_ids: set[str] = set()
        for fd in fields:
            all_ids.update(per_field.get(fd, {}).keys())
        ebook_count = len(all_ids)
        timestamp = Timex.get_now()
        snapshots_state[str(target_id)] = {"timestamp": timestamp, "number_of_records": ebook_count}
        self._save_yaml(snap_yaml_path, snapshots_state)
        self._save_yaml(snap_dir / "_progress.yaml", progress)

        print(f"snapshot {target_id}: wrote {ebook_count} ebook(s), {total_csv}")
