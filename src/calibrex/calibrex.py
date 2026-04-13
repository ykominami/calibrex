import argparse
import logging
from pathlib import Path
from typing import Callable, cast

import yaml

from calibrex.appconfigx import AppConfigx
from calibrex.clix import Clix
from calibrex.command_fix import CommandFix
from calibrex.command_list import CommandList
from calibrex.command_setup import CommandSetup
from yklibpy.common.loggerx import Loggerx
from yklibpy.config.appconfig import AppConfig
from yklibpy.db.appstore import AppStore
from yklibpy.db.storex import Storex

CommandHandler = Callable[[argparse.Namespace], None]


class Calibrex:
    """`calibrex` CLI の各サブコマンドを起動する調停クラス。"""

    @classmethod
    def init_appstore(
        cls,
        *,
        prepare_db_file: bool = False,
        prepare_db_directory: bool = False,
    ) -> AppStore:
        """`calibrex` 用の `AppStore` を初期化して返す。"""
        Storex.set_file_type_dict(AppConfigx.file_type_dict)

        appstore = AppStore("calibrex", AppConfigx.file_assoc, None, AppConfigx.directory_assoc)
        appstore.prepare_config_file()
        if prepare_db_file:
            appstore.prepare_db_file()
        if prepare_db_directory:
            appstore.prepare_db_directory()

        return appstore

    @classmethod
    def _load_config_with_legacy_fallback(cls, appstore: AppStore) -> None:
        """設定を読み込み、空なら旧 `.yml` 設定へ後方互換でフォールバックする。"""
        appstore.load_file_config_all()  # type: ignore[no-untyped-call]
        config_assoc = appstore.get_file_assoc_from_config(AppConfigx.BASE_NAME_CONFIG) or {}
        if config_assoc:
            return

        config_store = appstore.file_assoc[AppConfig.KIND_CONFIG][AppConfigx.BASE_NAME_CONFIG][
            AppConfig.PATH
        ]
        config_path = Path(config_store.get_path())
        legacy_config_path = config_path.with_suffix(".yml")
        if not legacy_config_path.exists():
            return

        with open(legacy_config_path, "r", encoding="utf-8") as f:
            legacy_data_obj = yaml.safe_load(f) or {}
        if not isinstance(legacy_data_obj, dict):
            raise ValueError(f"Config root must be a mapping: {legacy_config_path}")
        legacy_data = cast(dict[str, object], legacy_data_obj)

        appstore.file_assoc[AppConfig.KIND_CONFIG][AppConfigx.BASE_NAME_CONFIG][AppConfig.VALUE] = legacy_data

    @classmethod
    def setup(cls, args: argparse.Namespace) -> None:
        """`setup` サブコマンドを実行して初期設定を作成する。"""
        appstore = cls.init_appstore()
        CommandSetup(appstore).run()

    @classmethod
    def list(cls, args: argparse.Namespace) -> None:
        """`list` サブコマンドでメタデータを取得する。"""
        appstore = cls.init_appstore()
        cls._load_config_with_legacy_fallback(appstore)
        CommandList(appstore).run(args)

    @classmethod
    def fix(cls, args: argparse.Namespace) -> None:
        """`fix` サブコマンドでスナップショット領域を修復する。"""
        if args.verbose:
            Loggerx.set_log_level(logging.DEBUG)
            Loggerx.debug("verbose=True", __name__)
        else:
            Loggerx.set_log_level(logging.INFO)

        appstore = cls.init_appstore()
        cls._load_config_with_legacy_fallback(appstore)
        CommandFix(appstore).run(args)


def main() -> None:
    """CLI 引数を解析し、対応するサブコマンドハンドラを起動する。"""
    command_dict: dict[str, CommandHandler] = {
        Clix.SETUP: Calibrex.setup,
        Clix.LIST: Calibrex.list,
        Clix.FIX: Calibrex.fix,
    }

    clix = Clix("List Calibre ebooks via calibredb and save YAML/CSV snapshots", command_dict)
    args = clix.parse_args()
    args.func(args)
