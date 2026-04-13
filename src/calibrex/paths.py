import os
import shutil
import sys
from pathlib import Path

from yklibpy.config.appconfig import AppConfig
from yklibpy.db.appstore import AppStore

from calibrex.appconfigx import AppConfigx

_PROG_NAME = "calibrex"


class Paths:
    """`calibrex` が使うディレクトリ・ファイルのパス解決と旧レイアウトからの移行を担う。"""

    def __init__(self, appstore: AppStore) -> None:
        self.appstore = appstore

    def get_config_directory(self) -> Path:
        """`config.yaml` と同じ階層のコンフィグディレクトリを返す。"""
        path_store = self.appstore.file_assoc[AppConfig.KIND_CONFIG][AppConfigx.BASE_NAME_CONFIG][AppConfig.PATH]
        return Path(path_store.get_path()).parent

    def get_top_directory(self) -> Path:
        """スナップショット類を置くトップディレクトリを返す。"""
        home = Path.home()
        if sys.platform == "win32":
            local = os.environ.get("LOCALAPPDATA", str(home / "AppData" / "Local"))
            return Path(local) / _PROG_NAME
        return home / ".local" / "share" / _PROG_NAME

    def _legacy_snapshots_yaml_path(self) -> Path:
        """旧実装でコンフィグディレクトリ直下に置いていた `snapshots.yaml`。"""
        return self.get_config_directory() / "snapshots.yaml"

    def _legacy_snapshots_top_path(self) -> Path:
        """旧実装でコンフィグディレクトリ直下に置いていた `snapshots/`。"""
        return self.get_config_directory() / "snapshots"

    def migrate_legacy_snapshots_if_needed(self) -> None:
        """コンフィグ直下にだけスナップショットが残っている場合、トップディレクトリへ移す。"""
        top = self.get_top_directory()
        new_yaml = top / "snapshots.yaml"
        new_snap = top / "snapshots"
        legacy_yaml = self._legacy_snapshots_yaml_path()
        legacy_snap = self._legacy_snapshots_top_path()

        if new_yaml.exists():
            return
        if not legacy_yaml.exists() and not legacy_snap.exists():
            return

        top.mkdir(parents=True, exist_ok=True)
        if legacy_yaml.exists():
            shutil.move(str(legacy_yaml), str(new_yaml))
        if legacy_snap.exists():
            if new_snap.exists():
                for child in legacy_snap.iterdir():
                    dest = new_snap / child.name
                    if not dest.exists():
                        shutil.move(str(child), str(dest))
                try:
                    legacy_snap.rmdir()
                except OSError:
                    pass
            else:
                shutil.move(str(legacy_snap), str(new_snap))

    def snapshots_yaml_path(self) -> Path:
        """`snapshots.yaml` の絶対パス（トップディレクトリ直下）。"""
        return self.get_top_directory() / "snapshots.yaml"

    def snapshots_top_path(self) -> Path:
        """`snapshots/` トップディレクトリの絶対パス。"""
        return self.get_top_directory() / "snapshots"
