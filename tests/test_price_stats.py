from price_tools.price_stats import PriceStats


def test_get_price_summary_は最安値平均値最高値を計算する():
    # 準備
    stats = PriceStats()
    input_data = [
        {"name": "商品A", "price": 1000},
        {"name": "商品B", "price": 2000},
        {"name": "商品C", "price": 3000},
    ]

    # 実行
    result = stats.get_price_summary(input_data)

    # 確認
    assert result == {"min_price": 1000, "max_price": 3000, "avr_price": 2000}


def test_get_price_summary_は平均値を切り捨てで計算する():
    # 準備：25 // 2 = 12（割り切れないケース）
    stats = PriceStats()
    input_data = [
        {"name": "商品A", "price": 10},
        {"name": "商品B", "price": 15},
    ]

    # 実行
    result = stats.get_price_summary(input_data)

    # 確認：平均は切り捨てられて12になる
    assert result["avr_price"] == 12


def test_get_price_summary_はデータが空なら空辞書を返す():
    # 準備
    stats = PriceStats()

    # 実行
    result = stats.get_price_summary([])

    # 確認
    assert result == {}


def test_get_price_summary_は商品が1件でも計算できる():
    # 準備
    stats = PriceStats()
    input_data = [{"name": "商品A", "price": 500}]

    # 実行
    result = stats.get_price_summary(input_data)

    # 確認：1件だけなら最安値=平均値=最高値になる
    assert result == {"min_price": 500, "max_price": 500, "avr_price": 500}
