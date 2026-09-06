# 【Python初学者】楽天価格チェッカーを作ってみた ⑧（最終回） ― 全体統括（main_flow.py）

## はじめに

Python学習中のえりこです。シリーズ最終回です！

今回は **`main_flow.py`** の解説です。これまでのファイルすべてを組み合わせて、プログラム全体の処理を順番に実行するクラスです。「指揮者」のような役割を担っています。

---

## 🎯 本日のゴール

- クラスの `__init__` で複数のオブジェクトを準備する方法を理解する
- `try / except` で予期せぬエラーを安全に処理できるようになる
- 処理をメソッドに分割する設計の考え方を理解する

---

## 完成したコード

```python
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "./")))

from utils.logger import SimpleLogger
from api.rakuten_api import RakutenAPI
from price_tools.price_list_builder import PriceListBuilder
from price_tools.price_stats import PriceStats
from utils.csv_saver import CsvSaver
from utils.popup import PopupManager


class MainFlow:
    def __init__(self):
        # 各機能のクラスをインスタンス化して準備する
        self.logger_setup = SimpleLogger()
        self.logger       = self.logger_setup.get_logger()

        self.api       = RakutenAPI()
        self.builder   = PriceListBuilder()
        self.stats     = PriceStats()
        self.csv_saver = CsvSaver()

    # -----------------------
    # 1つ目のフロー：キーワードを入力してもらう
    # カンマ区切りで複数キーワードのAND検索に対応
    # -----------------------
    def input_keywords(self) -> tuple[str, str]:
        raw_input = PopupManager.ask_keywords()

        # カンマで分割して前後の空白を取り除く
        keyword_list = [kw.strip() for kw in raw_input.split(",") if kw.strip()]

        display_keyword = ", ".join(keyword_list)  # 画面表示用（カンマ+スペース）
        api_keyword     = " ".join(keyword_list)   # API送信用（スペース区切り）

        self.logger.info(f"入力キーワード：{display_keyword}")
        return display_keyword, api_keyword

    # -----------------------
    # 2つ目のフロー：楽天APIで複数ページを検索して全商品を取得する
    # -----------------------
    def fetch_all_products(self, api_keyword: str, max_pages: int = 5) -> list[dict]:
        all_products: list[dict] = []

        for page in range(1, max_pages + 1):
            self.logger.info(f"楽天API検索中... {page}/{max_pages}ページ目")
            api_data = self.api.search(api_keyword, page=page)

            if api_data is None:
                self.logger.warning(f"{page}ページ目の取得に失敗しました。スキップします。")
                continue

            products = self.api.format_product_data(api_data)

            if not products:
                self.logger.info(f"{page}ページ目：商品なし。検索を終了します。")
                break

            self.logger.info(f"{page}ページ目：{len(products)}件取得")
            all_products.extend(products)

        self.logger.info(f"全ページ取得完了：合計{len(all_products)}件")
        return all_products

    # -----------------------
    # 3つ目のフロー：フィルタリング・並び替え・統計計算
    # -----------------------
    def process_products(self, raw_list: list[dict]) -> tuple[list[dict], dict]:
        filtered_list = self.builder.filter_list(raw_list)

        if not filtered_list:
            self.logger.warning("フィルタリング後、有効な商品がありませんでした。")
            return [], {}

        sorted_list = self.builder.sort_by_price(filtered_list)
        summary     = self.stats.get_price_summary(sorted_list)

        return sorted_list, summary

    # -----------------------
    # 4つ目のフロー：結果を画面に表示する
    # -----------------------
    def print_result(self, display_keyword: str, sorted_list: list[dict], summary: dict) -> None:
        print("\n" + "="*50)
        print(f"  検索結果：{display_keyword}")
        print("="*50)

        if not sorted_list:
            print("該当商品が見つかりませんでした。")
            return

        print(f"有効ヒット件数：{len(sorted_list)}件")
        print(f"最安価格：{summary.get('min_price', '-'):,}円")
        print(f"平均価格：{summary.get('avr_price', '-'):,}円")
        print(f"最高価格：{summary.get('max_price', '-'):,}円")
        print("-"*50)
        print("▼ 上位10件（価格の安い順）")
        for i, product in enumerate(sorted_list[:10], start=1):
            print(f"  {i:>2}. {product['price']:>8,}円  {product['name'][:40]}")
        print("="*50)

    # -----------------------
    # 5つ目のフロー：CSVに保存する
    # -----------------------
    def save_csv(self, display_keyword: str, sorted_list: list[dict], summary: dict) -> None:
        filepath = self.csv_saver.save(
            keyword=display_keyword,
            summary=summary,
            product_list=sorted_list,
            count=len(sorted_list)
        )
        PopupManager.show_complete(filepath)

    # -----------------------
    # 全体を通して実行するメソッド
    # -----------------------
    def run(self) -> None:
        try:
            # ① キーワード入力
            display_keyword, api_keyword = self.input_keywords()

            # ② 楽天APIで検索（複数ページ）
            raw_list = self.fetch_all_products(api_keyword)

            if not raw_list:
                print("商品データを取得できませんでした。終了します。")
                return

            # ③ フィルタリング・並び替え・統計
            sorted_list, summary = self.process_products(raw_list)

            # ④ 結果を表示
            self.print_result(display_keyword, sorted_list, summary)

            if not sorted_list:
                return

            # ⑤ CSVに保存
            self.save_csv(display_keyword, sorted_list, summary)

        except ValueError as e:
            self.logger.error(f"入力エラー：{e}")
            PopupManager.show_error(str(e))

        except Exception as e:
            self.logger.error(f"予期せぬエラー：{e}")
            PopupManager.show_error(f"予期せぬエラーが発生しました。\n\n{e}")
```

---

## コードの詳細解説

### ① __init__ で全クラスを準備する

```python
def __init__(self):
    self.logger_setup = SimpleLogger()
    self.logger       = self.logger_setup.get_logger()

    self.api       = RakutenAPI()
    self.builder   = PriceListBuilder()
    self.stats     = PriceStats()
    self.csv_saver = CsvSaver()
```

`__init__` はインスタンス作成時に自動で呼ばれるメソッドです。ここで必要な全クラスをインスタンス化しておくことで、各メソッドから `self.api` `self.builder` のように使えるようになります。

これは「材料をキッチンに並べてから料理を始める」イメージです。

---

### ② 処理をメソッドに分ける設計

```python
def run(self) -> None:
    display_keyword, api_keyword = self.input_keywords()
    raw_list = self.fetch_all_products(api_keyword)
    sorted_list, summary = self.process_products(raw_list)
    self.print_result(display_keyword, sorted_list, summary)
    self.save_csv(display_keyword, sorted_list, summary)
```

`run()` メソッドは①〜⑤の処理を順番に呼び出すだけです。各処理の詳細は別メソッドに任せています。

**なぜ分けるのか？**
- `run()` を見るだけで全体の流れが一目でわかる
- 各メソッドが独立しているので、1つを修正しても他に影響しない
- 部分的なテストが書きやすくなる

---

### ③ tuple で複数の値を返す

```python
def input_keywords(self) -> tuple[str, str]:
    ...
    return display_keyword, api_keyword

# 呼び出し側
display_keyword, api_keyword = self.input_keywords()
```

Pythonはカンマで区切ることで複数の値をまとめて返せます（タプル）。受け取る側も同様にカンマで分けて受け取れます（アンパック）。

```python
# タプルの基本
def get_name_age():
    return "えりこ", 25

name, age = get_name_age()
# name → "えりこ"
# age  → 25
```

---

### ④ split() と strip() でキーワードを整形する

```python
keyword_list = [kw.strip() for kw in raw_input.split(",") if kw.strip()]
```

ユーザーが「青汁, 雑穀米 , 」と入力したとき（スペースや末尾のカンマが混じっている）、きれいに整形しています。

```python
raw_input = "青汁, 雑穀米 , "

# split(",") でカンマ区切り
raw_input.split(",")
# → ["青汁", " 雑穀米 ", " ", ""]

# strip() で前後の空白を除去
# if kw.strip() で空文字を除外
keyword_list = [kw.strip() for kw in raw_input.split(",") if kw.strip()]
# → ["青汁", "雑穀米"]
```

| メソッド | 役割 |
|----------|------|
| `split(",")` | カンマで区切りリストにする |
| `strip()` | 文字列の前後の空白（スペース・改行）を除去する |

---

### ⑤ for + range() でページ番号をループする

```python
for page in range(1, max_pages + 1):
```

`range(1, 6)` は `1, 2, 3, 4, 5` を生成します（6は含まない）。`max_pages = 5` のとき、`range(1, 6)` でページ1〜5をループします。

```python
# range() の基本
range(5)        # → 0, 1, 2, 3, 4
range(1, 6)     # → 1, 2, 3, 4, 5
range(1, 10, 2) # → 1, 3, 5, 7, 9（2ずつ増える）
```

---

### ⑥ extend() でリストを結合する

```python
all_products.extend(products)
```

`append()` は1つの要素を追加しますが、`extend()` はリストの中身を展開して追加します。

```python
# append と extend の違い
a = [1, 2, 3]
b = [4, 5]

a.append(b)   # → [1, 2, 3, [4, 5]]  ← リストがそのまま入る
a.extend(b)   # → [1, 2, 3, 4, 5]   ← 中身が展開される
```

複数ページの商品をまとめて1つのリストにするため `extend()` を使っています。

---

### ⑦ f文字列の書式指定

```python
print(f"最安価格：{summary.get('min_price', '-'):,}円")
print(f"  {i:>2}. {product['price']:>8,}円")
```

f文字列では `{変数:書式}` の形で表示形式を指定できます。

| 書式 | 意味 | 例 |
|------|------|----|
| `:,` | 3桁カンマ区切り | 1980 → 1,980 |
| `:>8` | 右寄せ（幅8文字） | 980 → `     980` |
| `:<10` | 左寄せ（幅10文字） | abc → `abc       ` |

価格の列を揃えて表示するために使っています。

---

### ⑧ try / except で2種類のエラーを分けて処理する

```python
try:
    ...
except ValueError as e:
    PopupManager.show_error(str(e))

except Exception as e:
    PopupManager.show_error(f"予期せぬエラーが発生しました。\n\n{e}")
```

`ValueError` はキャンセル時など「想定内のエラー」です。`Exception` はその他すべての「想定外のエラー」を受け取ります。

```
try
  ↓ エラー発生
except ValueError   ← まずこちらで確認（特定のエラー）
  ↓ 該当しない
except Exception    ← それ以外のすべてをここで受け取る
```

`except` は上から順番に評価されるため、**特定のエラーを先に書き、汎用的な `Exception` は最後**にするのがルールです。

---

## このプロジェクトを通じて学んだこと

全9回を通じて、次のPython知識が使われていました。

| ファイル | 主な学び |
|----------|----------|
| rakuten_api.py | `requests`、API連携、`.env`、`try/except` |
| price_list_builder.py | リスト内包表記、`any()`、`sorted()`、`lambda` |
| price_stats.py | `min()` `max()` `sum()`、`//` 整数除算 |
| csv_saver.py | `csv`モジュール、`datetime`、ファイル操作 |
| popup.py | `tkinter`、`@staticmethod`、イベント処理 |
| path_helper.py | `pathlib.Path`、`__file__`、`getattr()` |
| config.py | 定数の分離管理 |
| main_flow.py | クラス設計、`tuple`、`split/strip`、`extend()` |

---

## まとめ

`main_flow.py` はこのプロジェクトの指揮者です。各クラスを `__init__` で準備し、`run()` から順番に呼び出すだけのシンプルな設計にすることで、全体の流れが一目でわかるようになっています。

シリーズを通じて「実際に動くツールを作りながらPythonを学ぶ」ことを目標に書いてきました。間違いや改善点があれば、ぜひコメントで教えてください！

---

*シリーズ一覧（完結）*
- ① プロジェクト全体像とフォルダ構成
- ② 楽天APIリクエスト（rakuten_api.py）
- ③ フィルタリング・並び替え（price_list_builder.py）
- ④ 統計計算（price_stats.py）
- ⑤ CSV保存（csv_saver.py）
- ⑥ ポップアップUI（popup.py）
- ⑦ パス管理・設定（path_helper.py & config.py）
- **⑧ 全体統括（main_flow.py）** ← 今回（最終回）
