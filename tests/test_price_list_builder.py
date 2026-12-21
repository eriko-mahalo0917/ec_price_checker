from price_tools.price_list_builder import PriceListBuilder


def test_receive_product_data_はそのまま返す():
    # 準備
    builder = PriceListBuilder()
    input_data = [{"name": "商品A", "price": 1000}]

    # 実行
    result = builder.receive_product_data(input_data)

    # 確認：受け取ったデータがそのまま返ってくる
    assert result == input_data


def test_filter_list_は除外キーワードを含む商品を除く():
    # 準備：中古・訳あり・新品が混ざったデータ
    builder = PriceListBuilder()
    input_data = [
        {"name": "新品の時計", "price": 50000},
        {"name": "【中古】時計", "price": 5000},
        {"name": "訳あり時計", "price": 15000},
    ]

    # 実行
    result = builder.filter_list(input_data)

    # 確認：除外キーワードを含まない商品だけが残る
    assert result == [{"name": "新品の時計", "price": 50000}]


def test_filter_list_は大文字小文字を無視して除外する():
    # 準備：EXCLUDE_KEYWORDSには"used"が小文字で登録されている
    builder = PriceListBuilder()
    input_data = [{"name": "USED品 時計", "price": 3000}]

    # 実行
    result = builder.filter_list(input_data)

    # 確認：大文字でも除外される
    assert result == []


def test_filter_list_は空リストを渡すと空リストを返す():
    # 準備
    builder = PriceListBuilder()

    # 実行
    result = builder.filter_list([])

    # 確認
    assert result == []


def test_sort_by_price_は安い順に並び替える():
    # 準備：価格がバラバラなデータ
    builder = PriceListBuilder()
    input_data = [
        {"name": "商品A", "price": 3000},
        {"name": "商品B", "price": 1000},
        {"name": "商品C", "price": 2000},
    ]

    # 実行
    result = builder.sort_by_price(input_data)

    # 確認：price昇順に並んでいる
    assert [item["price"] for item in result] == [1000, 2000, 3000]


def test_sort_by_price_は空リストを渡すと空リストを返す():
    # 準備
    builder = PriceListBuilder()

    # 実行
    result = builder.sort_by_price([])

    # 確認
    assert result == []
