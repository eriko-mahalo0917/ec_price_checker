# 【Python初学者】楽天価格チェッカーを作ってみた ⑤ ― CSV保存（csv_saver.py）

## はじめに

Python学習中のえりこです。今回は **`utils/csv_saver.py`** の解説です。

検索した商品データをCSVファイルに保存する処理です。「ファイルの書き込み」「日付からファイル名を作る」「重複ファイル名の連番処理」など、実用的なファイル操作が学べます。

---

## 🎯 本日のゴール

- `csv` モジュールでCSVファイルを書き出す方法を理解する
- `datetime` で今日の日付を文字列にする方法を覚える
- `os.path.exists()` でファイルの存在確認ができるようになる
- `with open()` によるファイル操作の基本を理解する

---

## 完成したコード

```python
import csv
import os
import sys
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), "../"))

from utils.logger import SimpleLogger
from utils.path_helper import get_root_path
from config import (
    CSV_REPORT_TITLE,
    CSV_SUMMARY_HEADERS,
    CSV_LIST_TITLE,
    CSV_PRODUCT_HEADERS
)


class CsvSaver:
    def __init__(self):
        self.logger_setup = SimpleLogger()
        self.logger = self.logger_setup.get_logger()

    # -----------------------
    # 1つ目のフロー
    # ファイル名を生成する（同名ファイルがあれば連番を付ける）
    # -----------------------
    def build_filename(self, keyword: str, data_dir: str) -> str:
        # 今日の日付を yyyymmdd 形式で取得
        today = datetime.now().strftime("%Y%m%d")
        # スペースをアンダースコアに置換してファイル名を安全にする
        safe_keyword = keyword.replace(" ", "_").replace("　", "_")

        # まず連番なしで試し、存在すれば _2, _3 と増やす
        base     = f"{today}_{safe_keyword}"
        filename = f"{base}.csv"
        count    = 2
        while os.path.exists(os.path.join(data_dir, filename)):
            filename = f"{base}_{count}.csv"
            count += 1

        return filename

    # -----------------------
    # 2つ目のフロー
    # 保存先のパスを組み立てる（フォルダがなければ作成する）
    # -----------------------
    def build_filepath(self, filename: str) -> str:
        data_dir = os.path.join(get_root_path(), "data")
        os.makedirs(data_dir, exist_ok=True)
        return os.path.join(data_dir, filename)

    # -----------------------
    # 3つ目のフロー
    # CSVファイルに書き出す
    # -----------------------
    def save(self, keyword: str, summary: dict, product_list: list[dict], count: int) -> str:
        data_dir  = os.path.join(get_root_path(), "data")
        os.makedirs(data_dir, exist_ok=True)

        filename = self.build_filename(keyword, data_dir)
        filepath = self.build_filepath(filename)

        self.logger.info(f"CSVの保存を開始します: {filepath}")

        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)

            # ── サマリーセクション ──
            writer.writerow([CSV_REPORT_TITLE])
            writer.writerow(list(CSV_SUMMARY_HEADERS.values()))
            writer.writerow([
                keyword,
                summary.get("min_price", ""),
                summary.get("avr_price", ""),
                summary.get("max_price", ""),
                count,
            ])

            writer.writerow([])  # 空行（区切り）

            # ── 商品一覧セクション ──
            writer.writerow([CSV_LIST_TITLE])
            writer.writerow(CSV_PRODUCT_HEADERS)
            for product in product_list:
                writer.writerow([
                    product.get("price",        ""),
                    product.get("name",         ""),
                    product.get("shop",         ""),
                    product.get("url",          ""),
                    product.get("review_avg",   ""),
                    product.get("review_count", ""),
                ])

        self.logger.info(f"CSV保存完了: {filename}")
        return filepath
```

---

## 出力されるCSVのイメージ

```
■ 検索統計レポート
検索キーワード,最安価格,平均価格,最高価格,有効ヒット件数
青汁,980,1203,2980,42

■ 商品詳細（価格の安い順）
価格,商品名,ショップ名,商品URL,平均レビュー,レビュー件数
980,青汁 30包,健康ショップA,https://...,4.2,156
1080,有機青汁 1か月分,自然食品B,https://...,4.5,89
...
```

---

## コードの詳細解説

### ① datetime で今日の日付を文字列にする

```python
from datetime import datetime

today = datetime.now().strftime("%Y%m%d")
# → "20260405"
```

`datetime.now()` は「今この瞬間の日時」を取得します。`.strftime()` はその日時を好きな形式の文字列に変換するメソッドです。

| 書式 | 意味 | 例 |
|------|------|----|
| `%Y` | 4桁の西暦 | 2026 |
| `%m` | 2桁の月（ゼロ埋め） | 04 |
| `%d` | 2桁の日（ゼロ埋め） | 05 |
| `%H` | 2桁の時（24時間） | 14 |
| `%M` | 2桁の分 | 30 |

```python
# 他の使用例
datetime.now().strftime("%Y年%m月%d日")   # → "2026年04月05日"
datetime.now().strftime("%Y%m%d_%H%M")   # → "20260405_1430"
```

---

### ② str.replace() でファイル名を安全にする

```python
safe_keyword = keyword.replace(" ", "_").replace("　", "_")
```

ファイル名にスペース（半角・全角）が入っていると、OSによっては扱いにくくなることがあります。`replace()` で全部アンダースコアに置き換えて安全なファイル名にしています。

```python
# replace() の基本
"青汁 雑穀米".replace(" ", "_")   # → "青汁_雑穀米"
"青汁　雑穀米".replace("　", "_") # → "青汁_雑穀米"
```

---

### ③ os.path.exists() でファイルの存在確認

```python
while os.path.exists(os.path.join(data_dir, filename)):
    filename = f"{base}_{count}.csv"
    count += 1
```

同じキーワードで同じ日に2回実行すると、同名ファイルが作られて上書きされてしまいます。それを防ぐために、ファイルが存在すれば `_2`, `_3` と連番を付けるようにしています。

```python
os.path.exists("パス")  # ファイルまたはフォルダが存在すれば True
```

`while` ループで「存在しなくなるまでカウントを増やす」という流れです。

```
1回目: 20260405_青汁.csv が存在しない → そのまま使用
2回目: 20260405_青汁.csv が存在する → 20260405_青汁_2.csv を確認
       20260405_青汁_2.csv が存在しない → こちらを使用
```

---

### ④ os.makedirs() でフォルダを作成する

```python
os.makedirs(data_dir, exist_ok=True)
```

`data` フォルダが存在しない場合に自動で作成します。`exist_ok=True` をつけると、フォルダがすでに存在してもエラーにならず、何もしないで続けてくれます。

```python
os.makedirs("data")              # フォルダがすでにあればエラー
os.makedirs("data", exist_ok=True)  # フォルダがあってもOK
```

---

### ⑤ with open() でファイルを開く

```python
with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow([...])
```

`with open()` はファイルを開いて処理する定番の書き方です。`with` ブロックを抜けると自動でファイルが閉じられます（閉じ忘れを防げる）。

| 引数 | 意味 |
|------|------|
| `filepath` | 開くファイルのパス |
| `"w"` | 書き込みモード（上書き） |
| `newline=""` | CSVで改行が二重にならないようにする設定 |
| `encoding="utf-8-sig"` | Excelで文字化けしないUTF-8（BOM付き） |

**`encoding="utf-8-sig"` について：** 通常の `utf-8` でCSVを保存するとExcelで開いたときに日本語が文字化けすることがあります。`utf-8-sig` はBOM（バイトオーダーマーク）付きで保存するため、Excelが「これはUTF-8だ」と認識してくれます。

---

### ⑥ csv.writer で行を書く

```python
writer = csv.writer(f)
writer.writerow(["列1", "列2", "列3"])  # 1行書く
```

`csv.writer` を使うと、リストを渡すだけで自動的にカンマ区切りの形式に変換して書き込んでくれます。文字にカンマが含まれていても、自動でダブルクォートで囲んでくれます。

```python
# 例
writer.writerow(["青汁, 雑穀米", 980, "健康ショップ"])
# → "青汁, 雑穀米",980,健康ショップ  （カンマ含む列は自動でクォート）
```

---

### ⑦ dict.values() でヘッダーを取り出す

```python
writer.writerow(list(CSV_SUMMARY_HEADERS.values()))
```

`config.py` では辞書でヘッダーを管理しています。

```python
# config.py
CSV_SUMMARY_HEADERS = {
    "keyword": "検索キーワード",
    "min":     "最安価格",
    "avg":     "平均価格",
    "max":     "最高価格",
    "count":   "有効ヒット件数"
}
```

`.values()` は辞書の値だけを取り出すメソッドです。`list()` で変換してから `writerow()` に渡しています。

```python
d = {"a": "名前", "b": "価格"}
list(d.values())  # → ["名前", "価格"]
```

---

## まとめ

| 学んだこと | ポイント |
|---|---|
| `datetime.now().strftime()` | 日付を好きな形式の文字列にする |
| `str.replace()` | 文字列の一部を別の文字に置き換える |
| `os.path.exists()` | ファイルが存在するか確認する |
| `while` + 連番 | 重複ファイル名を避ける実用パターン |
| `os.makedirs(exist_ok=True)` | フォルダを安全に作成する |
| `with open()` | ファイルを自動でクローズする書き方 |
| `encoding="utf-8-sig"` | ExcelでCSVを開いても文字化けしない設定 |
| `csv.writer` | リストをCSV形式で書き込む |

次回は **`utils/popup.py`**（tkinterによるポップアップUI）を解説します！

---

*シリーズ一覧*
- ① プロジェクト全体像とフォルダ構成
- ② 楽天APIリクエスト（rakuten_api.py）
- ③ フィルタリング・並び替え（price_list_builder.py）
- ④ 統計計算（price_stats.py）
- **⑤ CSV保存（csv_saver.py）** ← 今回
- ⑥ ポップアップUI（popup.py）
- ⑦ パス管理・設定（path_helper.py & config.py）
- ⑧ 全体統括（main_flow.py）
