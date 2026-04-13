# CalibredbParser 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `CalibredbParser` |
| モジュール | `calibrex.calibredb_parse` |
| 基底クラス | なし |
| 責務 | `calibredb list` サブプロセスの実行・出力解析、フィールド YAML の書き出し、全フィールドをまとめた CSV の書き出しを担う |

---

## 2. コンストラクタ

```
CalibredbParser(program: str)
```

| パラメータ | 型 | 説明 |
|---|---|---|
| `program` | `str` | `calibredb` 実行ファイルのフルパス |

---

## 3. メソッド一覧

### 3.1 `_parse_list_line`（内部）

```
_parse_list_line(line: str) -> tuple[str, str] | None
```

**目的**: `calibredb list` の 1 行を ebook ID と値に分割する。

**入力**: `calibredb list -f <field>` の標準出力 1 行。

**出力規則**:

| 条件 | 戻り値 |
|---|---|
| 空行または空白のみ | `None` |
| ID 列が `"id"`（大文字小文字不問）または数字以外 | `None`（ヘッダ行・不正行として除外） |
| 正常な行（ID が 1 列目、値が 2 列目以降） | `(ebook_id, value)` のタプル |
| 値列が存在しない行 | `(ebook_id, "")` |

**パース方法**: `str.split(None, 1)` で先頭空白区切り最大 2 分割。ebook ID が `\d+` に完全マッチするかを `re.fullmatch` で検証する。

---

### 3.2 `run_list_field`

```
run_list_field(field: str) -> dict[str, str]
```

**目的**: `calibredb list -f <field>` をサブプロセスで実行し、ebook ID → フィールド値の辞書を返す。

**実行コマンド**: `[self.program, "list", "-f", field]`

**実行オプション**:
- `capture_output=True`
- `text=True`、`encoding="utf-8"`、`errors="replace"`
- `check=False`（戻り値を手動で検証）

**成功条件**: `returncode == 0`

**失敗時**: `returncode != 0` のとき `RuntimeError` を送出する。メッセージには終了コードと stderr/stdout の内容を含める。

**戻り値**: `dict[str, str]`（キー: ebook ID 文字列、値: フィールド値文字列）。

---

### 3.3 `write_field_yaml`

```
write_field_yaml(path: Path, mapping: Mapping[str, str]) -> None
```

**目的**: フィールド値の辞書を YAML ファイルとして書き出す。

**書き出し仕様**:
- キー・値はともに `str()` で文字列化する。
- UTF-8 エンコーディング。
- `yaml.dump` の `allow_unicode=True`、`sort_keys=False`。
- 親ディレクトリが存在しない場合は `mkdir(parents=True, exist_ok=True)` で作成する。

**ファイルパス**: 呼び出し元が指定する任意の `Path`（通常 `snapshots/<ID>/<field>.yaml`）。

---

### 3.4 `write_total_csv`

```
write_total_csv(
    path: Path,
    fields: list[str],
    per_field: Mapping[str, Mapping[str, str]],
) -> None
```

**目的**: 全フィールドを結合したヘッダ付き CSV を書き出す。

**書き出し仕様**:
- 1 行目（ヘッダ）: `id, <field1>, <field2>, ...`（`fields` の順）。
- 以降の行: ebook ID 昇順（整数として数値ソート）で各フィールドの値を並べる。
- フィールドに ebook ID が存在しない場合は空文字列 `""` を出力する。
- UTF-8 エンコーディング、`newline=""` で `csv.writer` を使用。
- 親ディレクトリが存在しない場合は作成する。

**ファイルパス**: 呼び出し元が指定する任意の `Path`（通常 `snapshots/<ID>/total.csv`）。

---

## 4. エラー仕様

| 状況 | 例外 |
|---|---|
| `calibredb` の終了コードが 0 以外 | `RuntimeError` |

YAML / CSV 書き出し時の I/O エラーは Python 標準の `OSError` として自然に伝播する（本クラスで捕捉しない）。

---

## 5. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
