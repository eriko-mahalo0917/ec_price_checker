# 【Python初学者】楽天価格チェッカーを作ってみた ④ ― 統計計算（price_stats.py）

## はじめに

Python学習中のえりこです。今回は **`price_tools/price_stats.py`** の解説です。

商品リストから「最安値・平均価格・最高値」を計算するシンプルなファイルです。短いコードですが、Pythonの組み込み関数の使い方や整数除算など、実用的なポイントが詰まっています。

---

## 🎯 本日のゴール

- `min()` `max()` `sum()` `len()` の使い方を理解する
- リスト内包表記でリストから特定の値だけを取り出す方法を覚える
- `//`（整数除算）と `/`（通常の除算）の違いを理解する

---

## 完成したコード

```python
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from utils.logger import SimpleLogger


class PriceStats:
    def __init__(self):
        self.logger_setup = SimpleLogger()
        self.logger = self.logger_setup.get_logger()

    # -----------------------
    # 最安値・平均・最高値を計算して辞書で返す
    # データがない場合は空の辞書を返す
    # -----------------------
    def get_price_summary(self, product_data_list: list[dict]) -> dict:
        # データがない場合はここで終了
        if not product_data_list:
            self.logger.info("統計計算対象の商品はありません")
            return {}

        self.logger.info("価格サマリーの作成を開始します")

        # 価格だけのリストを作る（リスト内包表記）
        prices = [item["price"] for item in product_data_list]

        # 統計を計算して辞書にまとめる
        price_summary = {
            "min_price": min(prices),
            "max_price": max(prices),
            "avr_price": sum(prices) // len(prices),  # 切り捨てで平均を計算
        }

        self.logger.info(
            f"最安値={price_summary['min_price']}円 "
            f"平均={price_summary['avr_price']}円 "
            f"最高値={price_summary['max_price']}円"
        )
        return price_summary
```

---

## コードの詳細解説

### ① データが空のときの早期リターン

```python
if not product_data_list:
    self.logger.info("統計計算対象の商品はありません")
    return {}
```

`if not リスト名:` は「リストが空のとき」に `True` になります。

```python
# 空リストは False 扱いになる
not []      # → True
not [1, 2]  # → False
```

空のリストに対して `min()` や `max()` を呼ぶとエラーになるため、先にチェックして早めに処理を終わらせています。これを**早期リターン（early return）**と呼びます。条件が成立しない場合を先に処理してしまい、メインの処理をシンプルに書けます。

---

### ② リスト内包表記で価格だけ取り出す

```python
prices = [item["price"] for item in product_data_list]
```

商品データの辞書リストから、価格（数値）だけのリストを作っています。

```python
# 元のデータのイメージ
product_data_list = [
    {"name": "青汁A", "price": 980},
    {"name": "青汁B", "price": 1280},
    {"name": "青汁C", "price": 750},
]

# 価格だけのリストに変換
prices = [item["price"] for item in product_data_list]
# → [980, 1280, 750]
```

この後の `min()` `max()` `sum()` は「数値だけのリスト」に対して使いたいので、先に取り出しておきます。

---

### ③ min() / max() / sum() / len()

Pythonには数値を扱う便利な組み込み関数が揃っています。

```python
prices = [980, 1280, 750]

min(prices)   # → 750   （最小値）
max(prices)   # → 1280  （最大値）
sum(prices)   # → 3010  （合計）
len(prices)   # → 3     （件数）
```

これらはリストを引数に取って、1行で結果を返してくれます。自分でループを書く必要がありません。

---

### ④ // 整数除算（切り捨て除算）

```python
"avr_price": sum(prices) // len(prices)
```

Pythonには2種類の割り算があります。

```python
# 通常の割り算（小数点以下が残る）
10 / 3   # → 3.3333...（float型）

# 整数除算（小数点以下を切り捨て）
10 // 3  # → 3（int型）
```

価格の平均を表示するとき、`3333.33...円` と表示するより `3333円` の方が自然です。`//` を使うことで小数点以下を切り捨てた整数として計算できます。

---

### ⑤ 辞書で複数の値をまとめて返す

```python
price_summary = {
    "min_price": min(prices),
    "max_price": max(prices),
    "avr_price": sum(prices) // len(prices),
}
return price_summary
```

関数から複数の値を返したいとき、辞書にまとめるのは便利なパターンです。呼び出し元では `.get()` でキーを指定して取り出します。

```python
# 呼び出し元での使い方
summary = stats.get_price_summary(sorted_list)

print(summary.get("min_price", "-"))  # → 750
print(summary.get("avr_price", "-"))  # → 1003
print(summary.get("max_price", "-"))  # → 1280
```

`.get("キー", デフォルト値)` を使うと、キーが存在しない場合に `"-"` などを表示できるので安全です。

---

## まとめ

| 学んだこと | ポイント |
|---|---|
| `if not リスト:` | リストが空かどうかを確認する |
| 早期リターン | 条件が合わない場合を最初に処理してコードをシンプルにする |
| `[値 for 変数 in リスト]` | リストから特定の値だけを取り出す内包表記 |
| `min()` `max()` `sum()` `len()` | リストの集計に使える組み込み関数 |
| `//`（整数除算） | 小数点以下を切り捨てて整数で割り算する |
| 辞書で複数値を返す | 関連する値をまとめて返す実用的なパターン |

次回は **`utils/csv_saver.py`**（CSVファイルへの保存）を解説します！

---

*シリーズ一覧*
- ① プロジェクト全体像とフォルダ構成
- ② 楽天APIリクエスト（rakuten_api.py）
- ③ フィルタリング・並び替え（price_list_builder.py）
- **④ 統計計算（price_stats.py）** ← 今回
- ⑤ CSV保存（csv_saver.py）
- ⑥ ポップアップUI（popup.py）
- ⑦ パス管理・設定（path_helper.py & config.py）
- ⑧ 全体統括（main_flow.py）
