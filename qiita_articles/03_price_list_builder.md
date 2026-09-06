# 【Python初学者】楽天価格チェッカーを作ってみた ③ ― フィルタリング・並び替え（price_list_builder.py）

## はじめに

Python学習中のえりこです。今回は **`price_tools/price_list_builder.py`** の解説です。

楽天APIから取得した商品リストには、「中古品」「訳あり品」なども含まれています。このファイルでは、そういった不要な商品を除外して、価格の安い順に並び替える処理をしています。

Pythonらしい書き方の代表格である **リスト内包表記** と **lambda（ラムダ）** が登場します！

---

## 🎯 本日のゴール

- リスト内包表記の書き方と読み方を理解する
- `sorted()` と `lambda` で並び替えができるようになる
- `any()` と `not` を組み合わせた条件の書き方を覚える

---

## 完成したコード

```python
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from utils.logger import SimpleLogger
from config import EXCLUDE_KEYWORDS


class PriceListBuilder:
    def __init__(self):
        self.logger_setup = SimpleLogger()
        self.logger = self.logger_setup.get_logger()

    # -----------------------
    # 1つ目のフロー
    # 中古・訳ありなどを除外するフィルタリング
    # -----------------------
    def filter_list(self, product_data_list: list[dict]) -> list[dict]:
        self.logger.info(f"除外キーワード: {EXCLUDE_KEYWORDS}")

        filtered_list = [
            product for product in product_data_list
            if not any(
                keyword.lower() in product["name"].lower()
                for keyword in EXCLUDE_KEYWORDS
            )
        ]

        removed_count = len(product_data_list) - len(filtered_list)
        self.logger.info(f"{removed_count}件除外。残り: {len(filtered_list)}件")

        return filtered_list

    # -----------------------
    # 2つ目のフロー
    # 価格の安い順に並び替える
    # -----------------------
    def sort_by_price(self, product_data_list: list[dict]) -> list[dict]:
        self.logger.info("商品を価格順（安い順）へ並び替えます")

        sorted_list = sorted(product_data_list, key=lambda item: item["price"])

        self.logger.info("並び替え完了")
        return sorted_list
```

---

## コードの詳細解説

### ① 除外キーワードの設定（config.py から）

```python
from config import EXCLUDE_KEYWORDS
```

`config.py` に除外したい言葉を一覧で定義してあります。

```python
# config.py の中身
EXCLUDE_KEYWORDS = ["中古", "訳あり", "ジャンク", "used", "アウトレット"]
```

除外ワードをコードの中に直接書くのではなく、設定ファイルにまとめておくことで、後から追加・変更がしやすくなります。

---

### ② リスト内包表記とは

Pythonには「リストを素早く作る」書き方として **リスト内包表記** があります。

まず普通の書き方（forループ）から確認しましょう：

```python
# 普通のforループで偶数だけのリストを作る
numbers = [1, 2, 3, 4, 5, 6]
evens = []
for n in numbers:
    if n % 2 == 0:
        evens.append(n)
# evens → [2, 4, 6]
```

これをリスト内包表記で書くと：

```python
# リスト内包表記で同じ処理
evens = [n for n in numbers if n % 2 == 0]
# evens → [2, 4, 6]
```

構造はこうです：

```
[ 残す要素  for  各要素  in  元のリスト  if  条件 ]
```

---

### ③ filter_list() の読み方

```python
filtered_list = [
    product for product in product_data_list
    if not any(
        keyword.lower() in product["name"].lower()
        for keyword in EXCLUDE_KEYWORDS
    )
]
```

少し複雑に見えますが、分解して読むと理解できます。

**Step 1：基本の形**
```python
[product for product in product_data_list if 条件]
# → product_data_list の各商品を、条件を満たすものだけ残す
```

**Step 2：条件の中の `any()`**
```python
any(keyword.lower() in product["name"].lower() for keyword in EXCLUDE_KEYWORDS)
```

`any()` は「いずれか1つでも True なら True を返す」関数です。

```python
# 例：除外キーワードのどれかが商品名に含まれるか確認
product["name"] = "【中古】青汁 30包"

any(
    keyword.lower() in product["name"].lower()
    for keyword in ["中古", "訳あり", "ジャンク"]
)
# "中古" が含まれているので → True
```

**Step 3：`not` で条件を反転**
```python
if not any(...)
```

`not` をつけることで「除外キーワードが含まれていない商品だけ残す」という意味になります。

```
any(...) が True（除外ワードあり）→ not True = False → リストに入れない
any(...) が False（除外ワードなし）→ not False = True → リストに入れる
```

**Step 4：`.lower()` で大文字小文字を無視**
```python
keyword.lower() in product["name"].lower()
```

`.lower()` は文字列をすべて小文字に変換するメソッドです。「Used」「USED」「used」など表記ゆれがあっても、すべて `"used"` として比較できます。

---

### ④ sorted() と lambda で並び替え

```python
sorted_list = sorted(product_data_list, key=lambda item: item["price"])
```

**`sorted()`** はリストを並び替えた**新しいリスト**を返す組み込み関数です（元のリストは変わりません）。

**`key`** 引数に「何を基準に並び替えるか」を指定します。

**`lambda`** は名前のない関数（無名関数）を作る書き方です。

```python
# lambda の基本形
lambda 引数: 返す値

# 例
lambda item: item["price"]
# → item を受け取って item["price"] を返す
```

つまり `key=lambda item: item["price"]` は「各商品の price キーの値を基準に並び替えて」という意味です。

```python
# わかりやすい例
items = [
    {"name": "りんご", "price": 150},
    {"name": "バナナ", "price": 80},
    {"name": "みかん", "price": 120},
]

sorted_items = sorted(items, key=lambda item: item["price"])
# → [{"name": "バナナ", ...80}, {"name": "みかん", ...120}, {"name": "りんご", ...150}]
```

高い順（降順）にしたい場合は `reverse=True` を追加します：

```python
sorted_items = sorted(items, key=lambda item: item["price"], reverse=True)
```

---

### ⑤ list[dict] の型ヒント

```python
def filter_list(self, product_data_list: list[dict]) -> list[dict]:
```

`list[dict]` は「辞書が入ったリスト」という型ヒントです。Python 3.9 以降で使えます。引数と戻り値の型を明示することで、コードを読んだ人が「どんなデータが入ってくるか・出ていくか」をすぐ把握できます。

---

## まとめ

| 学んだこと | ポイント |
|---|---|
| リスト内包表記 | `[値 for 変数 in リスト if 条件]` でリストを1行で作れる |
| `any()` | リストのいずれか1つでも条件を満たせば True |
| `not any()` | 「どれも含まない」という条件に変換 |
| `.lower()` | 大文字小文字を無視して比較できる |
| `sorted()` | リストを並び替えた新しいリストを返す |
| `lambda` | 名前のない小さな関数を作る |
| `config.py` に定数を分離 | 設定値をコードから分けて管理しやすくする |

次回は **`price_tools/price_stats.py`**（統計計算）を解説します！

---

*シリーズ一覧*
- ① プロジェクト全体像とフォルダ構成
- ② 楽天APIリクエスト（rakuten_api.py）
- **③ フィルタリング・並び替え（price_list_builder.py）** ← 今回
- ④ 統計計算（price_stats.py）
- ⑤ CSV保存（csv_saver.py）
- ⑥ ポップアップUI（popup.py）
- ⑦ パス管理・設定（path_helper.py & config.py）
- ⑧ 全体統括（main_flow.py）
