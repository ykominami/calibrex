# Calibrex 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `Calibrex` |
| モジュール | `calibrex.calibrex` |
| 基底クラス | なし |
| 責務 | CLI エントリポイントから各サブコマンドを受け取り、`AppStore` 初期化・設定読み込みを行って対応する `Command*` クラスへ処理を委譲する調停クラス |

すべてのメソッドはクラスメソッドであり、インスタンスを生成して使用することはない。

---

## 2. クラスメソッド一覧

### 2.1 `init_appstore`

```
Calibrex.init_appstore(
    *,
    prepare_db_file: bool = False,
    prepare_db_directory: bool = False,
) -> AppStore
```

**目的**: `calibrex` 用の `AppStore` を初期化して返す。

**処理手順**:
1. `Storex.set_file_type_dict(AppConfigx.file_type_dict)` でファイル種別辞書を登録する。
2. `AppStore("calibrex", AppConfigx.file_assoc, None, AppConfigx.directory_assoc)` でストアを構築する。
3. `appstore.prepare_config_file()` を呼ぶ。
4. `prepare_db_file=True` のとき `appstore.prepare_db_file()` を呼ぶ。
5. `prepare_db_directory=True` のとき `appstore.prepare_db_directory()` を呼ぶ。
6. 構築した `AppStore` インスタンスを返す。

**戻り値**: 初期化済み `AppStore`

---

### 2.2 `_load_config_with_legacy_fallback`

```
Calibrex._load_config_with_legacy_fallback(appstore: AppStore) -> None
```

**目的**: 設定を読み込み、`.yaml` が空の場合に旧拡張子 `.yml` ファイルへ後方互換でフォールバックする。

**処理手順**:
1. `appstore.load_file_config_all()` を呼び出す。
2. `AppConfigx.BASE_NAME_CONFIG` に対応する設定が空でなければ終了（フォールバック不要）。
3. 対応する `.yml` ファイルが存在しなければ終了。
4. `.yml` ファイルを UTF-8 で読み込み `yaml.safe_load` する。
5. YAML ルートがマッピングでない場合は `ValueError` を送出する。
6. 読み込んだデータを `appstore.file_assoc` の `VALUE` に直接セットする。

**前提条件**: `.yml` ファイルのルートが YAML マッピング（`dict`）であること。

---

### 2.3 `setup`

```
Calibrex.setup(args: argparse.Namespace) -> None
```

**目的**: `setup` サブコマンドを実行する。

**処理**: `init_appstore()` で `AppStore` を初期化し、`CommandSetup(appstore).run()` を呼ぶ。

---

### 2.4 `list`

```
Calibrex.list(args: argparse.Namespace) -> None
```

**目的**: `list` サブコマンドを実行する。

**処理**: `init_appstore()` で `AppStore` を初期化し、`_load_config_with_legacy_fallback` で設定を読み込んだのち `CommandList(appstore).run(args)` を呼ぶ。

---

### 2.5 `fix`

```
Calibrex.fix(args: argparse.Namespace) -> None
```

**目的**: `fix` サブコマンドを実行する。

**処理**:
1. `args.verbose` が真のとき `Loggerx` のログレベルを `DEBUG` に設定し、デバッグログを出力する。
2. `args.verbose` が偽のとき `INFO` に設定する。
3. `init_appstore()` → `_load_config_with_legacy_fallback` → `CommandFix(appstore).run(args)` の順に呼ぶ。

---

## 3. モジュールレベル関数

### `main`

```
main() -> None
```

**目的**: CLI エントリポイント。`pyproject.toml` の `calibrex = "calibrex.calibrex:main"` として登録される。

**処理**:
1. サブコマンドハンドラ辞書を構築する（`setup` → `Calibrex.setup`、`list` → `Calibrex.list`、`fix` → `Calibrex.fix`）。
2. `Clix` にハンドラ辞書を渡してインスタンスを生成する。
3. `clix.parse_args()` で引数を解析する。
4. `args.func(args)` でハンドラを呼び出す。

---

## 4. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
