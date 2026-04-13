# CommandList 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `CommandList` |
| モジュール | `calibrex.command_list` |
| 基底クラス | `yklibpy.command.command.Command` |
| 責務 | `calibrex list` サブコマンドの処理を担う。設定から `calibredb` パスとフィールド一覧を読み込み、各フィールドの YAML・total.csv・`_progress.yaml`・`snapshots.yaml` を更新する |

---

## 2. コンストラクタ

```
CommandList(appstore: AppStore)
```

| パラメータ | 型 | 説明 |
|---|---|---|
| `appstore` | `AppStore` | 初期化・設定読み込み済みのアプリケーションストア |

---

## 3. メソッド一覧

### 3.1 `run`

```
run(args: argparse.Namespace) -> None
```

**目的**: `list` サブコマンドの主処理を実行する。

**処理手順**:

1. `Paths(self.appstore)` を生成し `migrate_legacy_snapshots_if_needed()` を呼ぶ。
2. 設定から `program_calibredb`（文字列）と `fields`（文字列リスト）を取得する。どちらも不正な場合は `ValueError` を送出する。
3. `snapshots_top_path()` を取得し存在しなければ作成する。`snapshots.yaml` を読み込む。
4. 既存のスナップショット ID リストを収集し `max_id` を求める（存在しない場合は 0）。
5. `args.force` の値に基づいてターゲット ID を決定する（後述）。
6. スナップショットディレクトリ `snapshots/<target_id>/` を作成する。
7. `CalibredbParser(program)` を生成する。
8. 各フィールドについてループ処理を行う（後述）。
9. `total.csv` を書き出す。
10. `snapshots.yaml` に `{timestamp, number_of_records}` エントリを追加・更新する。
11. `_progress.yaml` を書き出す。
12. 標準出力にスナップショット ID・ebook 件数・CSV パスを表示する。

---

#### ターゲット ID の決定ロジック

| 条件 | 決定値 |
|---|---|
| `--force` が指定されている | `max_id + 1`（常に新規） |
| `--force` なし、`max_id > 0` かつ最新スナップショットが完了済み | 処理をスキップして終了（再取得不要メッセージを表示） |
| `--force` なし、`max_id > 0` かつ最新スナップショットが未完了 | `max_id`（再開） |
| `--force` なし、スナップショットが存在しない | `1`（`max_id + 1 = 1`） |

**スナップショット完了条件**: `snapshots/<id>/` に全フィールドの `.yaml` と `total.csv` が存在する。

---

#### フィールドループの処理

| 条件 | 処理 |
|---|---|
| `<field>.yaml` が既に存在し `--force` でない | 既存ファイルを読み込んで再利用する（`calibredb` を実行しない） |
| それ以外 | `CalibredbParser.run_list_field(field)` を実行して YAML を書き出す |
| 例外発生時 | `_progress.yaml` に `{ok: 0, fail: 1, error: <メッセージ>}` を記録し例外を再送出する |

---

### 3.2 `_snapshot_complete`（内部）

```
_snapshot_complete(snap_dir: Path, fields: list[str]) -> bool
```

**目的**: スナップショットディレクトリが完了済みかどうかを判定する。

**完了条件**:
- `snap_dir` がディレクトリとして存在する。
- 全フィールドに対応する `<field>.yaml` が存在する。
- `total.csv` が存在する。

---

### 3.3 `_collect_snapshot_ids`（内部）

```
_collect_snapshot_ids(snapshots_top: Path) -> list[int]
```

**目的**: `snapshots_top` 直下の数値名ディレクトリの ID を昇順で返す。

`snapshots_top` が存在しない場合は空リストを返す。

---

### 3.4 `_load_field_yaml`（内部）

```
_load_field_yaml(path: Path) -> dict[str, str]
```

**目的**: フィールド YAML を読み込み `dict[str, str]` として返す。値が `None` の場合は空文字列に変換する。

---

### 3.5 `_load_yaml_mapping`（内部）

```
_load_yaml_mapping(path: Path) -> dict[str, Any]
```

**目的**: YAML ファイルを読み込みマッピングとして返す。ファイルが存在しない場合は空辞書を返す。YAML ルートがマッピングでない場合は `ValueError` を送出する。

---

### 3.6 `_save_yaml`（内部）

```
_save_yaml(path: Path, data: dict[str, Any]) -> None
```

**目的**: 辞書を YAML ファイルに書き出す。親ディレクトリが存在しない場合は作成する。`allow_unicode=True`、`sort_keys=False`。

---

## 4. エラー仕様

| 状況 | 例外 |
|---|---|
| `program_calibredb` が未設定または文字列でない | `ValueError` |
| `fields` が文字列リストでない | `ValueError` |
| YAML ルートがマッピングでない | `ValueError` |
| `calibredb` の終了コードが 0 以外 | `RuntimeError`（`CalibredbParser` から伝播） |

---

## 5. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
