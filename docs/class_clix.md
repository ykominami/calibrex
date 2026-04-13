# Clix 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `Clix` |
| モジュール | `calibrex.clix` |
| 基底クラス | なし |
| 責務 | `calibrex` の `argparse` サブコマンド構造（`setup` / `list` / `fix`）を組み立て、コマンドライン引数を解析する |

---

## 2. 型エイリアス

```
CommandHandler = Callable[[argparse.Namespace], None]
```

サブコマンドハンドラの型。`argparse.Namespace` を受け取り `None` を返す呼び出し可能オブジェクト。

---

## 3. クラス定数

| 定数名 | 値 | 説明 |
|---|---|---|
| `SETUP` | `"setup"` | `setup` サブコマンドの名前 |
| `LIST` | `"list"` | `list` サブコマンドの名前 |
| `FIX` | `"fix"` | `fix` サブコマンドの名前 |

---

## 4. コンストラクタ

```
Clix(description: str, command_dict: dict[str, CommandHandler])
```

| パラメータ | 型 | 説明 |
|---|---|---|
| `description` | `str` | `argparse` パーサーのヘルプに表示するプログラム説明文 |
| `command_dict` | `dict[str, CommandHandler]` | キー `"setup"` / `"list"` / `"fix"` にそれぞれのハンドラをマップした辞書 |

**初期化処理**:
1. `yklibpy.cli.Cli` を `description` で構築する。
2. `Cli.get_subparsers("command")` でサブパーサーグループを取得する。
3. `setup` サブパーサーを追加し、`command_dict["setup"]` を `func` デフォルトとして登録する。
4. `list` サブパーサーを追加し、`command_dict["list"]` を `func` デフォルトとして登録する。`--force` / `-f` フラグを追加する（後述）。
5. `fix` サブパーサーを追加し、`command_dict["fix"]` を `func` デフォルトとして登録する。`--verbose` / `-v` フラグを追加する（後述）。

---

## 5. サブコマンド定義

### 5.1 `setup`

| 項目 | 内容 |
|---|---|
| ヘルプ | `"Detect calibredb and write config.yaml"` |
| オプション | なし |

### 5.2 `list`

| 項目 | 内容 |
|---|---|
| ヘルプ | `"Fetch metadata via calibredb into snapshots"` |
| オプション | `--force` / `-f`（`store_true`）: 常に新規スナップショットを作成し全フィールドを再取得する |

### 5.3 `fix`

| 項目 | 内容 |
|---|---|
| ヘルプ | `"Remove empty snapshot dirs and reconcile snapshots.yaml"` |
| オプション | `--verbose` / `-v`（`store_true`）: デバッグログを有効にする |

---

## 6. メソッド一覧

### 6.1 `parse_args`

```
parse_args() -> argparse.Namespace
```

**目的**: `sys.argv` からコマンドライン引数を解析する。

**戻り値**: 解析結果の `argparse.Namespace`。呼び出し後に `self.args` にも保持する。

---

## 7. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
