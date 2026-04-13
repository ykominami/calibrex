from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Mapping, cast

import yaml
from yklibpy.command.command import Command
from yklibpy.common.loggerx import Loggerx
from yklibpy.common.timex import Timex
from yklibpy.db.appstore import AppStore

from calibrex.paths import Paths


class CommandFix(Command):
    """`snapshots/` 下の空ディレクトリ削除と `snapshots.yaml` の整合。"""

    def __init__(self, appstore: AppStore) -> None:
        self.appstore = appstore

    def _remove_empty_directories(self, root: Path) -> int:
        """`root` 配下の空ディレクトリを再帰的に削除する。`root` 自体は削除しない。"""
        removed = 0
        for dirpath_str, _, _ in os.walk(str(root), topdown=False):
            dirpath = Path(dirpath_str)
            if dirpath == root:
                continue
            if not any(dirpath.iterdir()):
                dirpath.rmdir()
                removed += 1
                Loggerx.debug(f"_remove_empty_directories | removed: {dirpath}", __name__)
        return removed

    def _collect_numeric_subdirectory_ids(self, top: Path) -> list[int]:
        """直下の数値名ディレクトリ ID を昇順で返す。"""
        counts: list[int] = []
        if not top.is_dir():
            return counts
        for child in top.iterdir():
            if child.is_dir() and child.name.isdigit():
                counts.append(int(child.name))
        return sorted(counts)

    def _reconcile_snapshots_yaml(
        self,
        snapshots_assoc: dict[str, object],
        existing_ids: list[int],
    ) -> dict[str, object]:
        """実在するスナップショット ID のみを残し、欠けている ID は既定エントリで補う。"""
        reconciled: dict[str, object] = {}
        timestamp = Timex.get_now()
        for sid in existing_ids:
            key = str(sid)
            if key in snapshots_assoc:
                reconciled[key] = snapshots_assoc[key]
            else:
                reconciled[key] = {"timestamp": timestamp, "number_of_records": 0}
        return reconciled

    def _load_yaml_file(self, path: Path) -> dict[str, object]:
        if not path.exists():
            return {}
        with open(path, "r", encoding="utf-8") as f:
            data_obj = yaml.safe_load(f) or {}
        if not isinstance(data_obj, dict):
            raise ValueError(f"YAML root must be a mapping: {path}")
        return cast(dict[str, object], data_obj)

    def _save_yaml_file(self, path: Path, data: Mapping[str, object]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(dict(data), f, allow_unicode=True, sort_keys=False)

    def run(self, args: argparse.Namespace) -> None:
        paths = Paths(self.appstore)
        paths.migrate_legacy_snapshots_if_needed()

        snapshots_top = paths.snapshots_top_path()
        if not snapshots_top.is_dir():
            snapshots_top.mkdir(parents=True, exist_ok=True)

        removed = self._remove_empty_directories(snapshots_top)
        Loggerx.debug(f"CommandFix.run | removed {removed} empty directories", __name__)

        existing_ids = self._collect_numeric_subdirectory_ids(snapshots_top)
        snap_path = paths.snapshots_yaml_path()
        current = self._load_yaml_file(snap_path)
        reconciled = self._reconcile_snapshots_yaml(current, existing_ids)
        self._save_yaml_file(snap_path, reconciled)
        Loggerx.debug(
            f"CommandFix | snapshots.yaml updated, ids={existing_ids}",
            __name__,
        )
