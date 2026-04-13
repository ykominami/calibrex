# AppConfigx 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `AppConfigx` |
| モジュール | `calibrex.appconfigx` |
| 基底クラス | `yklibpy.config.appconfig.AppConfig` |
| 責務 | `calibrex` 固有の設定キー定数・デフォルトフィールド一覧・ファイル種別マッピングを提供する |

---

## 2. クラス定数

### 2.1 設定キー定数

| 定数名 | 値 | 説明 |
|---|---|---|
| `KEY_PROGRAM_CALIBREDB` | `"program_calibredb"` | `config.yaml` 内で `calibredb` 実行ファイルのフルパスを格納するキー |
| `KEY_FIELDS` | `"fields"` | `config.yaml` 内でフィールド一覧を格納するキー |

### 2.2 デフォルトフィールド一覧

`FIELDS: list[str]` — `calibredb -f` に渡すフィールド名のデフォルト順序付きリスト。

```
title, authors, tags, timestamp, formats, identifiers, isbn, pubdate, publisher, uuid
```

`config.yaml` の `fields` キーが未設定の場合にこの値がフォールバックとして用いられる。

### 2.3 ファイル種別マッピング

| クラス属性 | 説明 |
|---|---|
| `file_type_dict` | 基底クラスの辞書に `FILE_TYPE_YAML → ".yaml"` を追加したマッピング |
| `file_type_reverse_dict` | 拡張子 → ファイル種別の逆引き辞書（`file_type_dict` から自動生成） |
| `file_synonym_dict` | 基底クラスの辞書に `".yml" → ".yaml"` を追加（旧拡張子の後方互換） |
| `file_assoc` | `AppConfig.file_assoc` のディープコピー（`calibrex` 固有の変更を加えるための独立コピー） |
| `directory_assoc` | `AppConfig.directory_assoc` のディープコピー（同上） |

---

## 3. 継承関係

```
AppConfig (yklibpy)
  └── AppConfigx (calibrex)
```

`AppConfigx` はインスタンスを生成せず、クラス属性・定数の提供のみを目的とする。

---

## 4. 利用箇所

| 利用クラス | 用途 |
|---|---|
| `Calibrex` | `init_appstore()` で `file_type_dict`・`file_assoc`・`directory_assoc` を `AppStore` / `Storex` に渡す |
| `CommandSetup` | `KEY_PROGRAM_CALIBREDB`・`KEY_FIELDS`・`FIELDS` を `config.yaml` 書き出し時に使用 |
| `CommandList` | `KEY_PROGRAM_CALIBREDB`・`KEY_FIELDS`・`FIELDS` を設定読み込み時に使用 |

---

## 5. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
