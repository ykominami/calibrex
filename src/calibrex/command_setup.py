import os
import shutil
import sys
from pathlib import Path

from yklibpy.command.command import Command
from yklibpy.db.appstore import AppStore

from calibrex.appconfigx import AppConfigx
from calibrex.paths import Paths


class CommandSetup(Command):
    """初回設定: `calibredb` のパス検出、`config.yaml` と空のスナップショット領域を用意する。"""

    def __init__(self, appstore: AppStore) -> None:
        self.appstore = appstore

    def _detect_calibredb_path(self) -> str | None:
        """PATH および代表的なインストール先から `calibredb` 実行ファイルを探す。"""
        for name in ("calibredb", "calibredb.exe"):
            found = shutil.which(name)
            if found:
                return found
        if sys.platform == "win32":
            program_files = os.environ.get("ProgramFiles", r"C:\Program Files")
            program_files_x86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
            candidates = [
                Path(program_files) / "Calibre2" / "calibredb.exe",
                Path(program_files_x86) / "Calibre2" / "calibredb.exe",
                Path.home() / "AppData" / "Local" / "Programs" / "Calibre" / "calibredb.exe",
            ]
            for p in candidates:
                if p.is_file():
                    return str(p)
        return None

    def run(self) -> None:
        calibredb = self._detect_calibredb_path()
        if not calibredb:
            raise RuntimeError(
                "calibredb が見つかりません。Calibre をインストールするか PATH を通してから再実行してください。"
            )
        data: dict[str, object] = {
            AppConfigx.KEY_PROGRAM_CALIBREDB: calibredb,
            AppConfigx.KEY_FIELDS: list(AppConfigx.FIELDS),
        }
        self.appstore.output_config(AppConfigx.BASE_NAME_CONFIG, data)

        paths = Paths(self.appstore)
        paths.migrate_legacy_snapshots_if_needed()

        paths.get_config_directory().mkdir(parents=True, exist_ok=True)
        paths.get_top_directory().mkdir(parents=True, exist_ok=True)
        paths.snapshots_top_path().mkdir(parents=True, exist_ok=True)
        snap_yaml = paths.snapshots_yaml_path()
        if not snap_yaml.exists():
            snap_yaml.write_text("{}\n", encoding="utf-8")
        print(f"wrote config: program_calibredb={calibredb}")
        print(f"snapshots directory: {paths.snapshots_top_path()}")
