import pytest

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


def test_calculate_price_change_rate_は値下げ時にマイナスになる():
    # 準備：1000円 → 800円（値下げ）
    stats = PriceStats()

    # 実行
    result = stats.calculate_price_change_rate(previous_price=1000, current_price=800)

    # 確認：(800-1000)/1000*100 = -20.0
    assert result == -20.0


def test_calculate_price_change_rate_は値上げ時にプラスになる():
    # 準備：1000円 → 1200円（値上げ）
    stats = PriceStats()

    # 実行
    result = stats.calculate_price_change_rate(previous_price=1000, current_price=1200)

    # 確認：(1200-1000)/1000*100 = 20.0
    assert result == 20.0


def test_calculate_price_change_rate_は変化なしなら0になる():
    # 準備：1000円 → 1000円（変化なし）
    stats = PriceStats()

    # 実行
    result = stats.calculate_price_change_rate(previous_price=1000, current_price=1000)

    # 確認
    assert result == 0.0


def test_calculate_price_change_rate_は割り切れない場合小数第1位に丸める():
    # 準備：3円 → 1円（割り切れないケース）
    stats = PriceStats()

    # 実行
    result = stats.calculate_price_change_rate(previous_price=3, current_price=1)

    # 確認：(1-3)/3*100 = -66.666... → -66.7
    assert result == -66.7


def test_calculate_price_change_rate_は最小の有効値1円同士でも計算できる():
    # 準備：1円 → 1円（最小の有効値）
    stats = PriceStats()

    # 実行
    result = stats.calculate_price_change_rate(previous_price=1, current_price=1)

    # 確認
    assert result == 0.0


def test_calculate_price_change_rate_はprevious_priceが0ならValueError():
    # 準備
    stats = PriceStats()

    # 実行・確認：previous_priceが0円はありえないデータなのでエラーにする
    with pytest.raises(ValueError):
        stats.calculate_price_change_rate(previous_price=0, current_price=800)


def test_calculate_price_change_rate_はprevious_priceが負の値ならValueError():
    # 準備
    stats = PriceStats()

    # 実行・確認：previous_priceが負の値はありえないデータなのでエラーにする
    with pytest.raises(ValueError):
        stats.calculate_price_change_rate(previous_price=-100, current_price=800)


def test_calculate_price_change_rate_はcurrent_priceが0ならValueError():
    # 準備
    stats = PriceStats()

    # 実行・確認：current_priceが0円はありえないデータなのでエラーにする
    with pytest.raises(ValueError):
        stats.calculate_price_change_rate(previous_price=1000, current_price=0)


def test_calculate_price_change_rate_はcurrent_priceが負の値ならValueError():
    # 準備
    stats = PriceStats()

    # 実行・確認：current_priceが負の値はありえないデータなのでエラーにする
    with pytest.raises(ValueError):
        stats.calculate_price_change_rate(previous_price=1000, current_price=-800)
