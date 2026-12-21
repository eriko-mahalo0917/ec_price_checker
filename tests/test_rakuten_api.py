import requests

from api.rakuten_api import RakutenAPI


def test_format_product_data_は必要な項目だけを取り出す():
    # 準備：楽天APIのレスポンスを模したデータ
    api = RakutenAPI()
    api_data = {
        "Items": [
            {
                "Item": {
                    "itemName": "青汁 30包",
                    "itemPrice": 1980,
                    "itemUrl": "https://example.com/item1",
                    "shopName": "健康ショップ",
                    "reviewAverage": 4.5,
                    "reviewCount": 10,
                }
            }
        ]
    }

    # 実行
    result = api.format_product_data(api_data)

    # 確認：必要な項目だけが辞書として取り出せている
    assert result == [
        {
            "name": "青汁 30包",
            "price": 1980,
            "url": "https://example.com/item1",
            "shop": "健康ショップ",
            "review_avg": 4.5,
            "review_count": 10,
        }
    ]


def test_format_product_data_はレビューがない商品は0になる():
    # 準備：reviewAverage, reviewCountが存在しないデータ
    api = RakutenAPI()
    api_data = {
        "Items": [
            {
                "Item": {
                    "itemName": "商品A",
                    "itemPrice": 1000,
                    "itemUrl": "https://example.com/item2",
                    "shopName": "ショップA",
                }
            }
        ]
    }

    # 実行
    result = api.format_product_data(api_data)

    # 確認：レビュー情報がない場合は0になる
    assert result[0]["review_avg"] == 0
    assert result[0]["review_count"] == 0


def test_format_product_data_はItemsが空なら空リストを返す():
    # 準備
    api = RakutenAPI()

    # 実行
    result = api.format_product_data({"Items": []})

    # 確認
    assert result == []


def test_format_product_data_はItemsキー自体がなくても空リストを返す():
    # 準備：get("Items", [])で安全に処理される想定
    api = RakutenAPI()

    # 実行
    result = api.format_product_data({})

    # 確認
    assert result == []


class _FakeResponse:
    """requests.getの戻り値を模したダミークラス"""

    def __init__(self, json_data):
        self._json_data = json_data

    def raise_for_status(self):
        pass

    def json(self):
        return self._json_data


def test_search_は成功時にレスポンスのdictを返す(monkeypatch):
    # 準備：requests.getを成功レスポンスに差し替える
    fake_response = _FakeResponse({"Items": []})
    monkeypatch.setattr(
        "api.rakuten_api.requests.get",
        lambda *args, **kwargs: fake_response,
    )
    api = RakutenAPI()

    # 実行
    result = api.search("青汁", page=1)

    # 確認
    assert result == {"Items": []}


def test_search_は通信エラー時にNoneを返す(monkeypatch):
    # 準備：requests.getが例外を送出するように差し替える（400/429などを想定）
    def raise_error(*args, **kwargs):
        raise requests.exceptions.RequestException("Bad Request")

    monkeypatch.setattr("api.rakuten_api.requests.get", raise_error)
    api = RakutenAPI()

    # 実行
    result = api.search("青汁", page=1)

    # 確認：例外が発生してもNoneが返り、呼び出し元を止めない
    assert result is None
