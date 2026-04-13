from __future__ import annotations

import csv
import re
import subprocess
from collections.abc import Mapping
from pathlib import Path

import yaml


class CalibredbParser:
    """`calibredb list` の実行・出力解析・スナップショットファイル書き出しを担う。"""

    def __init__(self, program: str) -> None:
        """`program`: `calibredb` 実行ファイルのフルパス。"""
        self.program = program

    def _parse_list_line(self, line: str) -> tuple[str, str] | None:
        """`calibredb list` の 1 行を id と値に分割する。ヘッダ行は None を返す。"""
        stripped = line.strip()
        if not stripped:
            return None
        parts = stripped.split(None, 1)
        ebook_id = parts[0]
        value = parts[1] if len(parts) > 1 else ""
        if ebook_id.lower() == "id" or not re.fullmatch(r"\d+", ebook_id):
            return None
        return ebook_id, value

    def run_list_field(self, field: str) -> dict[str, str]:
        """`calibredb list -f <field>` を実行し、id -> 値 の辞書を返す。"""
        proc = subprocess.run(
            [self.program, "list", "-f", field],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout or "").strip()
            raise RuntimeError(f"calibredb list failed (exit {proc.returncode}): {err}")

        result: dict[str, str] = {}
        for line in proc.stdout.splitlines():
            parsed = self._parse_list_line(line)
            if parsed is None:
                continue
            eid, val = parsed
            result[eid] = val
        return result

    def write_field_yaml(self, path: Path, mapping: Mapping[str, str]) -> None:
        """フィールド YAML を UTF-8 で書き出す。"""
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {str(k): str(v) for k, v in mapping.items()}
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, allow_unicode=True, sort_keys=False)

    def write_total_csv(
        self,
        path: Path,
        fields: list[str],
        per_field: Mapping[str, Mapping[str, str]],
    ) -> None:
        """全フィールドを結合したヘッダ付き CSV を書き出す。"""
        all_ids: set[str] = set()
        for fname in fields:
            all_ids.update(per_field.get(fname, {}).keys())
        sorted_ids = sorted(all_ids, key=lambda x: int(x))

        path.parent.mkdir(parents=True, exist_ok=True)
        header = ["id", *fields]
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            for eid in sorted_ids:
                row = [eid]
                for field in fields:
                    row.append(per_field.get(field, {}).get(eid, ""))
                w.writerow(row)
