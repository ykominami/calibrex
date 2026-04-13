# CommandFix 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `CommandFix` |
| モジュール | `calibrex.command_fix` |
| 基底クラス | `yklibpy.command.command.Command` |
| 責務 | `calibrex fix` サブコマンドの処理を担う。`snapshots/` 下の空ディレクトリを削除し、`snapshots.yaml` の数値キーを実ディレクトリと整合させる |

---

## 2. コンストラクタ

```
CommandFix(appstore: AppStore)
```

| パラメータ | 型 | 説明 |
|---|---|---|
| `appstore` | `AppStore` | 初期化済みのアプリケーションストア |

---

## 3. メソッド一覧

### 3.1 `run`

```
run(args: argparse.Namespace) -> None
```

**目的**: `fix` サブコマンドの主処理を実行する。

**処理手順**:
1. `Paths(self.appstore)` を生成し、`migrate_legacy_snapshots_if_needed()` を呼ぶ。
2. `snapshots_top_path()` を取得し、存在しなければ作成する。
3. `_remove_empty_directories(snapshots_top)` を呼び、削除件数をデバッグログに記録する。
4. `_collect_numeric_subdirectory_ids(snapshots_top)` で実在するスナップショット ID リストを取得する。
5. `snapshots_yaml_path()` から現在の `snapshots.yaml` を読み込む。
6. `_reconcile_snapshots_yaml(current, existing_ids)` で整合済みデータを生成する。
7. 整合済みデータを `snapshots.yaml` に書き戻す。
8. デバッグログに整合後の ID リストを記録する。

---

### 3.2 `_remove_empty_directories`（内部）

```
_remove_empty_directories(root: Path) -> int
```

**目的**: `root` 配下の空ディレクトリを再帰的に削除する。

**制約**: `root` 自体は削除しない。

**処理**:
- `os.walk(str(root), topdown=False)` で葉から順に走査する。
- `root` 自身はスキップする。
- `dirpath.iterdir()` で内容が空のディレクトリのみ削除する。
- 削除のたびにデバッグログを出力する。

**戻り値**: 削除したディレクトリ数（`int`）。

---

### 3.3 `_collect_numeric_subdirectory_ids`（内部）

```
_collect_numeric_subdirectory_ids(top: Path) -> list[int]
```

**目的**: `top` 直下の数値名ディレクトリの ID を昇順で返す。

**条件**: `top` が存在しない場合は空リストを返す。数値名（`child.name.isdigit()`）のディレクトリのみ対象とする。

**戻り値**: 昇順ソート済みの整数 ID リスト。

---

### 3.4 `_reconcile_snapshots_yaml`（内部）

```
_reconcile_snapshots_yaml(
    snapshots_assoc: dict[str, object],
    existing_ids: list[int],
) -> dict[str, object]
```

**目的**: 実在するスナップショット ID のみを残した整合済みデータを返す。

**処理規則**:
- `existing_ids` に含まれる各 ID について、`snapshots_assoc` にエントリが存在すればそれを引き継ぐ。
- 存在しない場合は `{"timestamp": <現在時刻>, "number_of_records": 0}` を補完する。
- `snapshots_assoc` にあっても `existing_ids` に含まれない ID は除外する。

**戻り値**: 整合済みの `dict[str, object]`。

---

### 3.5 `_load_yaml_file`（内部）

```
_load_yaml_file(path: Path) -> dict[str, object]
```

**目的**: YAML ファイルを読み込みマッピングとして返す。

**規則**:
- ファイルが存在しない場合は空辞書 `{}` を返す。
- YAML ルートがマッピングでない場合は `ValueError` を送出する。

---

### 3.6 `_save_yaml_file`（内部）

```
_save_yaml_file(path: Path, data: Mapping[str, object]) -> None
```

**目的**: マッピングを YAML ファイルとして書き出す。

**書き出し仕様**:
- UTF-8 エンコーディング。
- `yaml.dump` の `allow_unicode=True`、`sort_keys=False`。
- 親ディレクトリが存在しない場合は作成する。

---

## 4. エラー仕様

| 状況 | 例外 |
|---|---|
| `snapshots.yaml` の YAML ルートがマッピングでない | `ValueError` |

---

## 5. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
