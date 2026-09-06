# 【Python初学者】楽天価格チェッカーを作ってみた ② ― 楽天APIリクエスト（rakuten_api.py）

## はじめに

Python学習中のえりこです。今回は **`api/rakuten_api.py`** の解説です。

このファイルは「楽天APIにお願いして商品データをもらってくる」役割を担っています。外部のサービスとPythonプログラムをつなぐ **API連携** の基本が学べます。

---

## 🎯 本日のゴール

- `requests` ライブラリで外部APIにリクエストを送る方法を理解する
- レスポンス（返ってきたデータ）から必要な情報だけを取り出せるようになる
- エラーハンドリングの書き方を覚える

---

## APIとは？

**API（Application Programming Interface）** とは、サービスが外部に公開している「問い合わせ窓口」のようなものです。

![楽天APIリクエスト・レスポンスの流れ](ここにQiitaへアップロードした画像URLを貼る)

楽天は「このURLにパラメータを送れば、商品データをJSON形式で返す」というAPIを公開しています。Pythonから `requests` ライブラリを使ってそのURLにアクセスします。

---

## SimpleLogger について

コード内で `self.logger.info(...)` という記述が出てきます。これはプロジェクト内で自作した **`SimpleLogger`** クラスを使ったログ出力です。

`print()` と似ていますが、時刻の自動付与・ログレベルによる色分け・ファイルへの保存などを一度にこなしてくれます。実装の詳細はこの記事では省きますが、各クラスの `__init__` で次のように準備して使っています。

```python
self.logger_setup = SimpleLogger()
self.logger = self.logger_setup.get_logger()

# 使い方
self.logger.info("正常な処理の記録")
self.logger.warning("注意が必要な状況")
self.logger.error("エラーが発生した")
```

---

## 完成したコード

```python
import requests
from typing import Optional
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from utils.logger import SimpleLogger
from utils.path_helper import get_env_path
from dotenv import load_dotenv

# .envファイルを読み込んでAPIキーを取得する
env_path = get_env_path()
load_dotenv(dotenv_path=env_path)


class RakutenAPI:
    def __init__(self):
        self.logger_setup = SimpleLogger()
        self.logger = self.logger_setup.get_logger()

    # -----------------------
    # 1つ目のフロー
    # 楽天APIに商品検索をリクエストして、結果を返す
    # -----------------------
    def search(self, product_name: str, page: int = 1) -> Optional[dict]:
        self.logger.info(f"楽天API検索を開始します: {product_name}")

        # APIのエンドポイント（URL）
        url = "https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20220601"

        # リクエストに渡すパラメータ
        params = {
            "applicationId": os.getenv("RAKUTEN_API_ID"),   # APIキー（.envから取得）
            "accessKey":     os.getenv("RAKUTEN_ACCESS_KEY"),
            "keyword":       product_name,                   # 検索ワード
            "format":        "json",                         # 返してほしい形式
            "hits":          30,                             # 1回で最大30件取得
            "page":          page,                           # 取得するページ番号
        }

        try:
            # GETリクエストを送信（最大10秒待つ）
            response = requests.get(url, params=params, timeout=10)
            # HTTPエラー（404, 500など）があれば例外を発生させる
            response.raise_for_status()
            # JSON形式でレスポンスを取得
            rakuten_response = response.json()

            self.logger.info("楽天API検索に成功しました")
            return rakuten_response

        except requests.exceptions.RequestException as e:
            # 通信エラー・HTTPエラー・タイムアウトをすべてここで受け取る
            self.logger.error(f"通信 or HTTPエラー: {e}")
            return None

    # -----------------------
    # 2つ目のフロー
    # APIのレスポンスから必要な情報だけを取り出す
    # -----------------------
    def format_product_data(self, api_data: dict) -> list[dict]:
        product_data_list: list[dict] = []

        # "Items" キーにある商品リストを1件ずつ処理する
        for raw_item in api_data.get("Items", []):
            product = raw_item["Item"]

            # 必要な情報だけ辞書にまとめる
            product_data = {
                "name":         product["itemName"],
                "price":        product["itemPrice"],
                "url":          product["itemUrl"],
                "shop":         product["shopName"],
                "review_avg":   product.get("reviewAverage", 0),
                "review_count": product.get("reviewCount", 0),
            }
            product_data_list.append(product_data)

        return product_data_list
```

---

## コードの詳細解説

### ① .env ファイルとAPIキーの管理

```python
from dotenv import load_dotenv

env_path = get_env_path()
load_dotenv(dotenv_path=env_path)
```

APIキーは外部に漏れてはいけない秘密情報です。コードに直接書くのではなく、`.env` ファイルに保存しておき、`python-dotenv` ライブラリで読み込みます。

```
# .env ファイルの中身（例）
RAKUTEN_API_ID=あなたのAPIキー
RAKUTEN_ACCESS_KEY=あなたのアクセスキー
```

```python
# コード側では os.getenv() で取り出す
os.getenv("RAKUTEN_API_ID")
```

これにより、コードをGitHubに公開してもAPIキーは隠したままにできます。

---

### ② requestsライブラリでGETリクエストを送る

```python
response = requests.get(url, params=params, timeout=10)
```

`requests.get()` は指定したURLにリクエストを送り、レスポンスを返す関数です。

| 引数 | 役割 |
|------|------|
| `url` | リクエスト先のURL |
| `params` | URLに付け加えるパラメータ（辞書形式） |
| `timeout=10` | 10秒以内に返答がなければエラーにする |

`params` に辞書を渡すと、自動的に URL の後ろに `?keyword=青汁&hits=30&...` のような形式で付け加えてくれます。

---

### ③ raise_for_status()

```python
response.raise_for_status()
```

HTTPのステータスコードをチェックするメソッドです。

- **200番台**：成功 → 何もしない
- **400番台**（例：404 Not Found）：クライアントエラー → 例外を発生させる
- **500番台**（例：500 Internal Server Error）：サーバーエラー → 例外を発生させる

このメソッドを使わないと、エラーが起きてもプログラムがそのまま進んでしまうことがあります。

---

### ④ response.json()

```python
rakuten_response = response.json()
```

APIのレスポンスはJSON形式（テキスト）で返ってきます。`.json()` を呼ぶとPythonの辞書（`dict`）に変換してくれます。

```python
# 返ってくるデータのイメージ（一部）
{
    "Items": [
        {
            "Item": {
                "itemName": "青汁 30包",
                "itemPrice": 1980,
                "itemUrl": "https://...",
                "shopName": "健康ショップ",
                ...
            }
        },
        ...
    ]
}
```

---

### ⑤ エラーハンドリング（try / except）

```python
try:
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()

except requests.exceptions.RequestException as e:
    self.logger.error(f"通信 or HTTPエラー: {e}")
    return None
```

`requests.exceptions.RequestException` は以下をすべてまとめてキャッチできる例外クラスです。

- `ConnectionError`：インターネット接続の問題
- `Timeout`：タイムアウト
- `HTTPError`：`raise_for_status()` が発生させたエラー

エラーが起きたときは `None` を返すことで、呼び出し元が「データが取れなかった」と判断できるようにしています。

---

### ⑥ Optional[dict] の型ヒント

```python
def search(self, product_name: str, page: int = 1) -> Optional[dict]:
```

`Optional[dict]` は「`dict` か `None` のどちらかを返します」という意味です。`from typing import Optional` でインポートして使います。エラー時に `None` を返す関数には `Optional` をつけておくと、読んだ人が「あ、Noneが返ることがあるんだ」とわかります。

---

### ⑦ dict.get() でキーを安全に取り出す

```python
product.get("reviewAverage", 0)
```

`辞書["キー"]` はキーが存在しないと `KeyError` が発生しますが、`.get("キー", デフォルト値)` を使うとキーがなくても安全に値を取り出せます。レビューがない商品もあるため、ここでは存在しない場合は `0` を返すようにしています。

---

### ⑧ リストへの追加：append()

```python
product_data_list.append(product_data)
```

`append()` はリストの末尾に要素を追加するメソッドです。ループのなかで1件ずつ辞書を作り、リストに追加していくのはとてもよく使うパターンです。

---

## まとめ

| 学んだこと | ポイント |
|---|---|
| `requests.get()` | URLにGETリクエストを送る |
| `params` | 辞書形式でURLパラメータを渡す |
| `timeout` | 一定時間で諦める設定 |
| `raise_for_status()` | HTTPエラーを例外に変換する |
| `.json()` | レスポンスをPythonの辞書に変換 |
| `try / except` | エラーを安全にキャッチする |
| `.get("キー", デフォルト)` | キーがなくても安全に値を取り出す |
| `.env` + `dotenv` | APIキーをコードから分離して管理する |

次回は **`price_tools/price_list_builder.py`**（フィルタリングと並び替え）を解説します！

---

*シリーズ一覧*
- ① プロジェクト全体像とフォルダ構成
- **② 楽天APIリクエスト（rakuten_api.py）** ← 今回
- ③ フィルタリング・並び替え（price_list_builder.py）
- ④ 統計計算（price_stats.py）
- ⑤ CSV保存（csv_saver.py）
- ⑥ ポップアップUI（popup.py）
- ⑦ パス管理・設定（path_helper.py & config.py）
- ⑧ 全体統括（main_flow.py）
