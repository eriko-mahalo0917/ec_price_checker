# 【Python初学者】楽天価格チェッカーを作ってみた ⑦ ― パス管理・設定（path_helper.py & config.py）

## はじめに

Python学習中のえりこです。今回は **`utils/path_helper.py`** と **`config.py`** をまとめて解説します。

どちらも「設定・定数を管理する」役割のファイルです。短いコードですが、実用的なプロジェクトでは欠かせない考え方が詰まっています。

---

## 🎯 本日のゴール

- `pathlib.Path` を使ったパス操作の基本を理解する
- `sys.frozen` で「Python実行」と「exe実行」を判定する仕組みを知る
- 定数を `config.py` にまとめる理由を理解する

---

## path_helper.py のコード

```python
from pathlib import Path
import sys


def get_root_path() -> Path:
    # exe（実行ファイル）として動いているか判定する
    # getattr(オブジェクト, 属性名, デフォルト値) → 属性がなければデフォルト値を返す
    if getattr(sys, "frozen", False):
        # exeの場合：exeファイルがある場所を「ルート」とする
        return Path(sys.executable).parent
    else:
        # Pythonスクリプトの場合：このファイルの2つ上の階層がルート
        return Path(__file__).parents[1]


def get_env_path() -> Path:
    # .envファイルのパスを返す（ルート直下）
    return get_root_path() / ".env"
```

---

## config.py のコード

```python
# 除外するキーワード（中古・訳ありなどを検索結果から外す）
EXCLUDE_KEYWORDS = ["中古", "訳あり", "ジャンク", "used", "アウトレット"]

# CSV サマリーセクションのタイトル
CSV_REPORT_TITLE = "■ 検索統計レポート"

# CSV サマリーのヘッダー（辞書形式）
CSV_SUMMARY_HEADERS = {
    "keyword": "検索キーワード",
    "min":     "最安価格",
    "avg":     "平均価格",
    "max":     "最高価格",
    "count":   "有効ヒット件数"
}

# CSV 商品一覧セクションのタイトル
CSV_LIST_TITLE = "■ 商品詳細（価格の安い順）"

# CSV 商品一覧のヘッダー
CSV_PRODUCT_HEADERS = ["価格", "商品名", "ショップ名", "商品URL", "平均レビュー", "レビュー件数"]
```

---

## コードの詳細解説

### ① pathlib.Path とは

`pathlib` はファイルパスを扱うモジュールです。昔は `os.path.join()` などを使っていましたが、`pathlib.Path` を使うとよりシンプルに書けます。

```python
from pathlib import Path

# パスの結合
path = Path("/Users/eriko") / "Documents" / "data.csv"
# → /Users/eriko/Documents/data.csv

# os.path.join() との比較（同じ意味）
import os
path = os.path.join("/Users/eriko", "Documents", "data.csv")
```

`/` 演算子でパスをつなげられるのが `pathlib` の特徴です。

---

### ② __file__ と parents[]

```python
return Path(__file__).parents[1]
```

**`__file__`** は「このPythonファイル自身のパス」を表す特殊変数です。

```python
# 例：このファイルが /ec_price_checker/utils/path_helper.py の場合

Path(__file__)          # → /ec_price_checker/utils/path_helper.py
Path(__file__).parent   # → /ec_price_checker/utils
Path(__file__).parents[1]  # → /ec_price_checker  ← これがルート
```

`parents[N]` は「N個上の階層」を返します。`parent` と `parents[0]` は同じ意味です。

---

### ③ sys.frozen でexeかPythonかを判定する

```python
if getattr(sys, "frozen", False):
    return Path(sys.executable).parent
else:
    return Path(__file__).parents[1]
```

このプロジェクトは `PyInstaller` を使ってexeファイルにもできます。exeとして実行されるとき、`sys.frozen` という属性が自動的に設定されます。

```python
# Pythonで実行したとき
sys.frozen  # → 存在しない（AttributeError になる）

# exeで実行したとき
sys.frozen  # → True
```

**`getattr(オブジェクト, 属性名, デフォルト値)`** は「属性が存在しない場合にデフォルト値を返す」関数です。`sys.frozen` が存在しない場合に `AttributeError` を起こさないため使っています。

```python
# 例
getattr(sys, "frozen", False)
# sys.frozen が存在すれば その値
# 存在しなければ False
```

`sys.executable` は「今実行しているファイルのパス」です。Pythonの場合はPythonインタープリター、exeの場合はexeファイルのパスになります。

---

### ④ Path の / 演算子でパスを組み合わせる

```python
def get_env_path() -> Path:
    return get_root_path() / ".env"
```

`pathlib.Path` は `/` 演算子でパスをつなげることができます。

```python
# 例
root = Path("/ec_price_checker")
env  = root / ".env"
# → /ec_price_checker/.env
```

`os.path.join()` より直感的で読みやすいのがメリットです。

---

### ⑤ config.py に定数をまとめる理由

```python
# config.py
EXCLUDE_KEYWORDS = ["中古", "訳あり", "ジャンク", "used", "アウトレット"]
```

定数（変わらない値）を各ファイルに散らばせず、1つの `config.py` にまとめることには次のメリットがあります。

**変更が1箇所で済む**

除外キーワードを追加したいとき、`config.py` だけ編集すれば全ファイルに反映されます。もし各ファイルに直接書いていたら、全ファイルを探して修正しなければなりません。

```python
# 呼び出し側（price_list_builder.py）
from config import EXCLUDE_KEYWORDS
```

**定数名は大文字のスネークケースが慣習**

Pythonでは変わらない値（定数）の変数名は `EXCLUDE_KEYWORDS` のように全大文字・アンダースコア区切りで書くのが慣習です。`exclude_keywords` との違いで「これは定数だ」と一目でわかります。

---

## まとめ

| 学んだこと | ポイント |
|---|---|
| `pathlib.Path` | `os.path` より直感的なパス操作 |
| `__file__` | このファイル自身のパスを取得する |
| `parents[N]` | N個上の階層のパスを取得する |
| `getattr(obj, attr, default)` | 属性が存在しない場合にデフォルト値を返す |
| `sys.frozen` | exeで実行されているか判定するフラグ |
| `Path / "文字列"` | `/` 演算子でパスをつなぐ |
| `config.py` に定数をまとめる | 変更箇所を1ファイルに集約して管理しやすくする |
| 定数は大文字のスネークケース | `EXCLUDE_KEYWORDS` のように書くのがPythonの慣習 |

次回はいよいよ最終回！ **`main_flow.py`**（全体を統括するクラス）を解説します。

---

*シリーズ一覧*
- ① プロジェクト全体像とフォルダ構成
- ② 楽天APIリクエスト（rakuten_api.py）
- ③ フィルタリング・並び替え（price_list_builder.py）
- ④ 統計計算（price_stats.py）
- ⑤ CSV保存（csv_saver.py）
- ⑥ ポップアップUI（popup.py）
- **⑦ パス管理・設定（path_helper.py & config.py）** ← 今回
- ⑧ 全体統括（main_flow.py）
