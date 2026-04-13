# calibrex 外部仕様書

## 1. 文書情報


| 項目   | 内容                                                                   |
| ---- | -------------------------------------------------------------------- |
| 対象   | calibrex（Calibre ライブラリのメタデータを `calibredb` で取得し、YAML / CSV に記録する CLI） |
| 対象読者 | ツール利用者、保守・実装担当者                                                      |
| 参照   | リポジトリ内の `CLAUDE.md`（設計・実装ガイダンス）。本書はその記述を外部向けに整理した製品仕様である。            |


**実装との関係**: 本書は上記参照に基づく**想定される挙動とファイル規約**を定める。リポジトリのソースが本書と一致しない場合は、実装の追従は別途行う。

`CLAUDE.md` における配置は次のとおりである。**Windows**では `config.yaml` を**コンフィグディレクトリ**（`%APPDATA%/calibrex`）に置き、`snapshots.yaml` と `snapshots/` は**トップディレクトリ**（`%LOCALAPPDATA%/calibrex`）に置く。**Unix 系**でも同様に、`config.yaml` は**コンフィグディレクトリ**（`~/.config/calibrex`）、`snapshots.yaml` と `snapshots/` は**トップディレクトリ**（`~/.local/share/calibrex`）に置く（`CLAUDE.md` の用語の定義に準拠）。現行ソースが `yklibpy` `AppStore` 由来の単一ディレクトリにまとめている場合は、本仕様への合わせ込みを別途行う。

---

## 2. 製品概要

calibrex は Python で実装されたコマンドラインツールである。Calibre 付属の `**calibredb`** を呼び出して電子書籍（ebook）のメタデータを取得し、設定されたフィールドごとに YAML に保存する。取得結果をマージしたヘッダ付き CSV を出力し、スナップショット単位で履歴を残す。初回は `**calibrex setup`** で `calibredb` のパス等を設定する。

---

## 3. 前提条件

- **Calibre**: ライブラリが利用可能であり、コマンドラインから `**calibredb`** を実行できること。
- **Python**: プロジェクトが要求するバージョン（`pyproject.toml` の `requires-python` に準拠）。
- **依存**: **yklibpy**（`AppStore`、`AppConfig`、`Loggerx`、`Timex`、`Command`、`Util`、`Cli`、`Storex` 等を利用）。

開発環境での導入例（参照元 `CLAUDE.md` に同じ）:

```bash
uv sync
uv pip install -e .
```

静的解析（開発者向け）:

```bash
uv run ruff check src/
uv run mypy src/
```

---

## 4. 用語定義

**ルートの対応（`CLAUDE.md` に準拠）**


| 用語              | Windows                   | Unix 系                    |
| --------------- | ------------------------- | ------------------------- |
| **コンフィグディレクトリ** | `%APPDATA%/calibrex`      | `~/.config/calibrex`      |
| **トップディレクトリ**   | `%LOCALAPPDATA%/calibrex` | `~/.local/share/calibrex` |


- **Windows**: **Roaming**（コンフィグディレクトリ）に `config.yaml` を置き、**Local**（トップディレクトリ）に `snapshots.yaml` と `snapshots/` を置く。
- **Unix 系**: **コンフィグディレクトリ**（`~/.config/calibrex`）に `config.yaml` を置き、**トップディレクトリ**（`~/.local/share/calibrex`）に `snapshots.yaml` と `snapshots/` を置く（Windows と同様にコンフィグとデータでルートが分かれる）。


| 用語                      | 説明                                                                                                                                                                                           |
| ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **コンフィグファイル**           | `config.yaml`。キーは後述の「設定仕様」に従う。**絶対パスの例**: Windows `%APPDATA%/calibrex/config.yaml`、Unix `~/.config/calibrex/config.yaml`。                                                                    |
| **snapshots ファイル**      | トップディレクトリ直下の `snapshots.yaml`。スナップショット ID をキーとし、値は `{timestamp: <タイムスタンプ>, number_of_records: <件数>}` のマップ形式のエントリ。**絶対パスの例**: Windows `%LOCALAPPDATA%/calibrex/snapshots.yaml`、Unix `~/.local/share/calibrex/snapshots.yaml`。 |
| **snapshot トップディレクトリ**  | トップディレクトリ直下の `snapshots/`。個別スナップショット用サブディレクトリの親。**絶対パスの例**: Windows `%LOCALAPPDATA%/calibrex/snapshots`、Unix `~/.local/share/calibrex/snapshots`。                                            |
| **スナップショット ID**         | スナップショットの作成回数に対応する数値 ID。ディレクトリ名および `snapshots.yaml` のキーとして用いる。                                                                                                                               |
| **個別スナップショットディレクトリ**    | `snapshots/<スナップショットID>/`（snapshot トップディレクトリ直下）。当該取得実行の成果物を格納する。                                                                                                                             |
| **フィールド値ファイル**          | `snapshots/<ID>/<field>.yaml`。ebook ID をキー、当該フィールドの値を値とするマッピング。                                                                                                                              |
| **マージ済み CSV**           | `snapshots/<ID>/total.csv`。全フィールドの YAML が揃ったあと、ヘッダ行付き CSV としてマージしたもの。                                                                                                                        |
| **スナップショット取得結果記録ファイル**  | `snapshots/<ID>/_progress.yaml`。当該実行の成否件数など、実行単位の統計（per-run stats）。                                                                                                                           |
| **snapshot 実行結果記録ファイル** | `CLAUDE.md` の用語。スナップショット ID をキー、タイムスタンプと EBOOK メタデータ件数を値とする索引。本仕様では `**snapshots.yaml`（トップディレクトリ直下）** に対応する。個別ディレクトリ内の `progress.yaml` とは役割が異なる。                                             |


**索引としての `snapshots.yaml`**: 「スナップショット ID → `{timestamp, number_of_records}`」のマップで履歴を保持し、`list` の冗長な `calibredb` 呼び出し抑制に用いる（`--force` 時はバイパス）。

---

## 5. 許可されるファイル・ディレクトリ（要件）

本ツールが**作成・利用してよい**のは、上記用語および後述「ファイル仕様」で規定したパス・ファイル名に限る（**コンフィグファイル** `config.yaml`、**トップディレクトリ**内の `snapshots.yaml` と `snapshots/` 配下。Windows ではコンフィグとトップが別ルートになり得る。Unix 系でも `~/.config/calibrex` と `~/.local/share/calibrex` のように別ルートとなる）。それ以外のパスへの副作用は仕様の対象外とする。

---

## 6. コマンド名とエントリポイント

- ユーザーが実行するコマンド名: `**calibrex`**（パッケージのコンソールスクリプト。`pyproject.toml` の定義に準拠）。
- 実装上は `main()` → `**Clix`**（`argparse` サブコマンド: `setup`、`list`、`fix`）→ `calibrex.setup()` / `calibrex.list()` / `calibrex.fix()` に相当する各ハンドラ、という流れを想定する（エントリポイントは `calibrex.calibrex:main`）。

---

## 7. CLI 仕様

### 7.1 サブコマンド一覧


| サブコマンド  | 概要                                                                                               |
| ------- | ------------------------------------------------------------------------------------------------ |
| `setup` | 初回設定。`calibredb` のフルパス検出、`config.yaml` の作成、トップディレクトリに空の `snapshots.yaml` と `snapshots/` を用意する。   |
| `list`  | メタデータ取得の主処理。`calibredb -f <field>` をフィールドごとに実行し、YAML・CSV・`snapshots.yaml`・`_progress.yaml` を更新する。 |
| `fix`   | 保守。`snapshots/` 配下の空ディレクトリ削除（トップ `snapshots/` 自体は削除しない）および `snapshots.yaml` と実ディレクトリ名の整合。        |


`CLAUDE.md` および想定実装に `**check` サブコマンドは含めない**。

### 7.2 `calibrex setup`

- **目的**: 利用開始に必要な設定ファイルと、スナップショット用の空ファイル・ディレクトリを用意する。
- **主な処理**: `CommandSetup` により `calibredb` のフルパスを検出し、`config.yaml` に反映する（`AppStore` を使用）。併せてトップディレクトリ側に空の `snapshots.yaml` と `snapshots/` を用意する想定（§4・§10）。

### 7.3 `calibrex list`

- **目的**: 設定された各フィールドについて `calibredb` を実行し、スナップショットを 1 件追加する。
- **オプション**:
  - `**--force`**: `snapshots.yaml` によるキャッシュ判断をバイパスし、冗長な `calibredb -f <field>` 呼び出し抑制を行わず再取得する。

その他のフラグ（例: verbose）は `CLAUDE.md` に明示がないため、本書では規定しない（実装に準拠）。

### 7.4 `calibrex fix`

- **目的**: 作業ディレクトリと `snapshots.yaml` の整合性を修復する。
- **処理内容**:
  - `snapshots/` 直下の**空のサブディレクトリ**を削除する。`snapshots/` ディレクトリ自体は削除しない。
  - `snapshots.yaml` の数値キーが、実在する `snapshots/<スナップショットID>/` と一致するよう調整する。

---

## 8. 設定仕様（`config.yaml`）

配置は §4 の**コンフィグファイル**絶対パスに従う（Windows: `%APPDATA%/calibrex/config.yaml`、Unix: `~/.config/calibrex/config.yaml`）。


| キー（論理名）             | 型の目安  | 説明                           |
| ------------------- | ----- | ---------------------------- |
| `program_calibredb` | 文字列   | `calibredb` 実行ファイルの**フルパス**。 |
| `fields`            | 文字列の列 | `calibredb -f` に渡すフィールド名の一覧。 |


**デフォルト想定フィールド集合**（`AppConfigx.FIELDS` 相当）:

`title`, `authors`, `tags`, `timestamp`, `formats`, `identifiers`, `isbn`, `pubdate`, `publisher`, `uuid`

実際の既定値は実装の `AppConfigx` に準拠する。

### 8.1 レガシー設定

設定読み込み時、`.yaml` が空で旧拡張子 `.yml` に内容がある場合は、後方互換のためそちらから読み込む（`_load_config_with_legacy_fallback`）。ルートがマッピングでない YAML はエラーとする。

---

## 9. データモデル（1 冊あたり）

`EbookInfo` 相当の属性（フィールド名は `calibredb` / 設定の `fields` と対応）:

- `ebook_id`
- `title`
- `authors`
- `tags`
- `timestamp`
- `formats`
- `identifiers`
- `isbn`
- `pubdate`
- `publisher`
- `uuid`

---

## 10. ファイル仕様

### 10.1 `snapshots.yaml`（トップディレクトリ直下）

- **配置**: **トップディレクトリ**直下（§4）。Windows では `%LOCALAPPDATA%/calibrex/snapshots.yaml`、Unix 系では `~/.local/share/calibrex/snapshots.yaml`。
- **形式**: YAML。
- **エントリ**: キーは**スナップショット ID**（数値）。値は `{timestamp: <タイムスタンプ>, number_of_records: <EBOOK 件数>}` のマップ形式。
- **役割**: 新規リスト取得時に更新。`list` はこれを参照して `**calibredb -f <field>` の冗長実行を避ける**（`--force` 時はこの抑制を行わない）。

### 10.2 `snapshots/<スナップショットID>/`

親ディレクトリは **トップディレクトリ**直下の `**snapshots/`**（§4 の snapshot トップディレクトリ）。


| ファイル            | 内容                                                   |
| --------------- | ---------------------------------------------------- |
| `<field>.yaml`  | キー: ebook ID、値: 当該フィールドの値（文字列等、実装に準拠）。               |
| `total.csv`     | 全 `<field>.yaml` が出力されたのち、**ヘッダ行付き CSV** としてマージしたもの。 |
| `_progress.yaml` | **当該スナップショット実行**の統計（成功件数・失敗件数等、per-run stats）。      |


### 10.3 スナップショット ID の採番

- 数値サブディレクトリ（list 回数カウンタ）は **1 から開始**し、既存の最大 ID の次番号を採用する。

---

## 11. 主要動作ルール

1. **フィールド取得**: 各フィールドについて `calibredb -f <field名>` を実行し、標準出力を解析する。
2. **パース**: 出力は**タブまたは可変空白区切り**として扱い、空白量のばらつきに耐える。
3. **キャッシュ**: `snapshots.yaml` により、不要な `calibredb` 再実行を避ける。`list --force` 指定時はこのキャッシュ判断をバイパスする。
4. **成果物の順序**: 各フィールドの YAML を書き出したうえで、条件が満たされたとき `total.csv` をヘッダ付きで生成する（「全フィールドの YAML が揃ったとき」という設計意図）。

---

## 12. 処理フロー（参考）

```mermaid
flowchart LR
  setupCmd[calibrex_setup] --> configFile[config_dir_config.yaml]
  setupCmd --> topDir[top_dir_ready]
  listCmd[calibrex_list] --> calibredb[calibredb_minus_f]
  calibredb --> fieldYaml[field_yaml_under_snapshots]
  fieldYaml --> totalCsv[total_csv]
  listCmd --> snapshotsYml[top_dir_snapshots.yaml]
  listCmd --> progressYml[per_snapshot__progress.yaml]
```



---

## 13. 依存ライブラリ（製品実行時）

- **yklibpy**: 設定・ストア・ログ・CLI 基盤等。

開発時の **mypy** / **ruff** は本ツールの実行仕様には含めない。

---

## 改訂履歴


| 日付         | 内容                                                                                                                                                |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-04-05 | 初版（`CLAUDE.md` に基づく外部仕様として作成。`calibredb` 表記の正規化、`progress.yaml` を `snapshots/<ID>/` 配下に統一、`check` は未規定と明記）                                        |
| 2026-04-05 | `CLAUDE.md` の用語に同期: コンフィグディレクトリとトップディレクトリを分離し、`snapshots.yaml`・`snapshots/` をトップディレクトリ配下に明記。実装差分の注記を §1 に追加。                                      |
| 2026-04-05 | 修正版 `CLAUDE.md` に追従: `snapshot 実行結果記録ファイル` と `snapshots.yaml` の対応を明記、`Clix` を `setup`/`list`/`fix` に更新、`check` 言及を削除。                             |
| 2026-04-05 | `CLAUDE.md` の用語の定義に同期: Unix の `config.yaml` は `~/.config/calibrex`、スナップショット類は `~/.local/share/calibrex`。§1・§4・§5・§8 のパス記述を更新（旧稿の Unix 単一路径記述を解消）。 |
| 2026-04-11 | `CLAUDE.md` 修正に追従: `snapshots.yaml` エントリのフォーマットをリスト形式からマップ形式（`timestamp` / `number_of_records` キー）に変更。`progress.yaml` を `_progress.yaml` に統一（§4・§7.1・§10.1・§10.2・§12）。 |


