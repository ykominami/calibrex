# Paths 外部仕様書

## 1. 概要

| 項目 | 内容 |
|---|---|
| クラス名 | `Paths` |
| モジュール | `calibrex.paths` |
| 基底クラス | なし |
| 責務 | `calibrex` が使うディレクトリ・ファイルのパス解決と、旧レイアウトから新レイアウトへの一回限りのマイグレーションを担う |

---

## 2. コンストラクタ

```
Paths(appstore: AppStore)
```

| パラメータ | 型 | 説明 |
|---|---|---|
| `appstore` | `AppStore` | 初期化済みのアプリケーションストア（コンフィグパスの解決に使用） |

---

## 3. パス定義

### 3.1 ディレクトリ体系

| 論理名 | Windows | Unix 系 |
|---|---|---|
| コンフィグディレクトリ | `%APPDATA%\calibrex` | `~/.config/calibrex` |
| トップディレクトリ | `%LOCALAPPDATA%\calibrex` | `~/.local/share/calibrex` |

---

## 4. メソッド一覧

### 4.1 `get_config_directory`

```
get_config_directory() -> Path
```

**目的**: `config.yaml` と同じ階層のコンフィグディレクトリを返す。

**処理**: `appstore.file_assoc` から `config.yaml` のパスを取得し、その親ディレクトリを返す。

---

### 4.2 `get_top_directory`

```
get_top_directory() -> Path
```

**目的**: スナップショット類を置くトップディレクトリを返す。

**処理**:
- `sys.platform == "win32"` のとき: `%LOCALAPPDATA%` 環境変数（未設定なら `~/AppData/Local`）配下の `calibrex/` を返す。
- それ以外のとき: `~/.local/share/calibrex/` を返す。

---

### 4.3 `snapshots_yaml_path`

```
snapshots_yaml_path() -> Path
```

**目的**: `snapshots.yaml` の絶対パスを返す。

**戻り値**: `<トップディレクトリ>/snapshots.yaml`

---

### 4.4 `snapshots_top_path`

```
snapshots_top_path() -> Path
```

**目的**: `snapshots/` トップディレクトリの絶対パスを返す。

**戻り値**: `<トップディレクトリ>/snapshots/`

---

### 4.5 `migrate_legacy_snapshots_if_needed`

```
migrate_legacy_snapshots_if_needed() -> None
```

**目的**: 旧レイアウト（コンフィグディレクトリ直下）にのみスナップショットが残っている場合に、トップディレクトリへ移動する一回限りのマイグレーションを行う。

**旧パス**:
- `<コンフィグディレクトリ>/snapshots.yaml`
- `<コンフィグディレクトリ>/snapshots/`

**新パス**:
- `<トップディレクトリ>/snapshots.yaml`
- `<トップディレクトリ>/snapshots/`

**処理手順**:
1. `<トップディレクトリ>/snapshots.yaml` が既に存在すれば何もしない（マイグレーション済み）。
2. 旧パスの両方が存在しない場合も何もしない（マイグレーション対象なし）。
3. トップディレクトリを `mkdir(parents=True, exist_ok=True)` で作成する。
4. 旧 `snapshots.yaml` が存在すれば新パスへ `shutil.move` する。
5. 旧 `snapshots/` が存在する場合:
   - 新 `snapshots/` が既に存在するとき: 旧ディレクトリの子要素を個別に移動し（移動先に同名がなければ）、旧ディレクトリを `rmdir` する（失敗しても無視）。
   - 新 `snapshots/` が存在しないとき: `shutil.move` でディレクトリごと移動する。

**冪等性**: 新 `snapshots.yaml` が既に存在する場合は何もしないため、複数回呼んでも安全。

---

### 4.6 `_legacy_snapshots_yaml_path`（内部）

```
_legacy_snapshots_yaml_path() -> Path
```

**戻り値**: `<コンフィグディレクトリ>/snapshots.yaml`（旧レイアウトのパス）

---

### 4.7 `_legacy_snapshots_top_path`（内部）

```
_legacy_snapshots_top_path() -> Path
```

**戻り値**: `<コンフィグディレクトリ>/snapshots/`（旧レイアウトのパス）

---

## 5. 改訂履歴

| 日付 | 内容 |
|---|---|
| 2026-04-13 | 初版 |
