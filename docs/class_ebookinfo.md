# EbookInfo 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `EbookInfo` |
| モジュール | `calibrex.ebookinfo` |
| 基底クラス | `dataclasses.dataclass`（デコレータ適用） |
| 責務 | 1 冊分の ebook メタデータを保持するデータクラス。フィールド名は `calibredb list -f` の出力列および `AppConfigx.FIELDS` と対応する |

---

## 2. フィールド定義

| フィールド名 | 型 | デフォルト値 | 説明 |
|---|---|---|---|
| `ebook_id` | `str` | （必須） | `calibredb` が付与する ebook の数値 ID（文字列型で保持） |
| `title` | `str` | `""` | 書名 |
| `authors` | `str` | `""` | 著者名 |
| `tags` | `str` | `""` | タグ |
| `timestamp` | `str` | `""` | Calibre 登録日時 |
| `formats` | `str` | `""` | ファイル形式（例: `EPUB, PDF`） |
| `identifiers` | `str` | `""` | 外部識別子（例: `isbn:...`） |
| `isbn` | `str` | `""` | ISBN |
| `pubdate` | `str` | `""` | 出版日 |
| `publisher` | `str` | `""` | 出版社名 |
| `uuid` | `str` | `""` | Calibre が管理する UUID |

`ebook_id` のみデフォルト値なし（インスタンス生成時に必ず指定する）。他フィールドはすべて省略可能で、省略時は空文字列となる。

---

## 3. 利用上の注意

- `EbookInfo` はデータ保持専用のデータクラスであり、ロジックを持たない。
- フィールドの値はすべて文字列として保持する（`calibredb` の出力が文字列であるため）。
- `dataclass` のデフォルト機能（`__init__`・`__repr__`・`__eq__`）がそのまま利用可能。

---

## 4. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
