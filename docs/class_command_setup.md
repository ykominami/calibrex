# CommandSetup 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `CommandSetup` |
| モジュール | `calibrex.command_setup` |
| 基底クラス | `yklibpy.command.command.Command` |
| 責務 | `calibrex setup` サブコマンドの処理を担う。`calibredb` のパスを検出し `config.yaml` を生成する。スナップショット用のディレクトリ・ファイルを準備する |

---

## 2. コンストラクタ

```
CommandSetup(appstore: AppStore)
```

| パラメータ | 型 | 説明 |
|---|---|---|
| `appstore` | `AppStore` | 初期化済みのアプリケーションストア |

---

## 3. メソッド一覧

### 3.1 `run`

```
run() -> None
```

**目的**: `setup` サブコマンドの主処理を実行する。

**処理手順**:
1. `_detect_calibredb_path()` で `calibredb` のフルパスを取得する。
2. パスが取得できない場合は `RuntimeError` を送出して終了する。
3. 設定データ `{program_calibredb: <path>, fields: <FIELDS>}` を構築する。
4. `appstore.output_config(AppConfigx.BASE_NAME_CONFIG, data)` で `config.yaml` を書き出す。
5. `Paths(self.appstore)` を生成し、`migrate_legacy_snapshots_if_needed()` を呼ぶ。
6. コンフィグディレクトリ・トップディレクトリ・`snapshots/` ディレクトリを `mkdir(parents=True, exist_ok=True)` で作成する。
7. `snapshots.yaml` が存在しない場合は `"{}\n"` で初期化する。
8. 標準出力に `calibredb` のパスと `snapshots/` のパスを表示する。

**副作用**（成功時に作成・更新されるファイル・ディレクトリ）:

| パス | 処理 |
|---|---|
| `<コンフィグディレクトリ>/config.yaml` | 設定を書き出す（上書き） |
| `<コンフィグディレクトリ>/` | 存在しなければ作成 |
| `<トップディレクトリ>/` | 存在しなければ作成 |
| `<トップディレクトリ>/snapshots/` | 存在しなければ作成 |
| `<トップディレクトリ>/snapshots.yaml` | 存在しなければ `{}` で作成 |

---

### 3.2 `_detect_calibredb_path`（内部）

```
_detect_calibredb_path() -> str | None
```

**目的**: `calibredb` の実行ファイルをシステムから探し、フルパスを返す。見つからない場合は `None` を返す。

**探索順序**:

1. `shutil.which("calibredb")` で PATH を検索する。
2. `shutil.which("calibredb.exe")` で PATH を検索する（Windows）。
3. Windows のみ：以下の代表的インストール先を順に確認する。
   - `%ProgramFiles%\Calibre2\calibredb.exe`
   - `%ProgramFiles(x86)%\Calibre2\calibredb.exe`
   - `~\AppData\Local\Programs\Calibre\calibredb.exe`

**戻り値**: 最初に見つかったフルパス文字列、または `None`。

---

## 4. エラー仕様

| 状況 | 例外 |
|---|---|
| `calibredb` が見つからない | `RuntimeError`（日本語メッセージ付き） |

---

## 5. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
