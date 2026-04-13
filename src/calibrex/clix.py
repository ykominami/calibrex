import argparse
from typing import Callable

from yklibpy.cli import Cli

CommandHandler = Callable[[argparse.Namespace], None]


class Clix:
    """`calibrex` のサブコマンドとオプション定義を構築する。"""

    SETUP = "setup"
    LIST = "list"
    FIX = "fix"

    def __init__(self, description: str, command_dict: dict[str, CommandHandler]) -> None:
        """`setup` / `list` / `fix` を登録する。"""
        self.cli = Cli(description)
        self.args: argparse.Namespace | None = None

        self.parser = self.cli.get_parser()
        subparsers = self.cli.get_subparsers("command")

        p_setup = subparsers.add_parser(self.SETUP, help="Detect calibredb and write config.yaml")
        p_setup.set_defaults(func=command_dict[self.SETUP])

        p_list = subparsers.add_parser(self.LIST, help="Fetch metadata via calibredb into snapshots")
        p_list.set_defaults(func=command_dict[self.LIST])
        p_list.add_argument(
            "-f",
            "--force",
            action="store_true",
            help="Always create a new snapshot and re-fetch all fields",
        )

        p_fix = subparsers.add_parser(self.FIX, help="Remove empty snapshot dirs and reconcile snapshots.yaml")
        p_fix.set_defaults(func=command_dict[self.FIX])
        p_fix.add_argument("-v", "--verbose", action="store_true")

    def parse_args(self) -> argparse.Namespace:
        """コマンドライン引数を解析して `argparse.Namespace` を返す。"""
        self.args = self.parser.parse_args()
        return self.args
