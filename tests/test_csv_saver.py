import csv

from utils.csv_saver import CsvSaver


def test_build_filename_はキーワードと日付から名前を作る():
    # 準備
    saver = CsvSaver()

    # 実行
    filename = saver.build_filename("青汁", "/tmp/dummy_dir_not_exists")

    # 確認：キーワードがそのままファイル名に含まれる
    assert "青汁" in filename
    assert filename.endswith(".csv")


def test_build_filename_はスペースをアンダースコアに置換する():
    # 準備
    saver = CsvSaver()

    # 実行
    filename = saver.build_filename("杜のすっぽん 黒酢", "/tmp/dummy_dir_not_exists")

    # 確認：半角スペースが"_"に置換される
    assert " " not in filename
    assert "杜のすっぽん_黒酢" in filename


def test_build_filename_は同名ファイルがあると連番を付ける(tmp_path):
    # 準備：同じキーワード・同日のファイルを先に作っておく
    saver = CsvSaver()
    base_filename = saver.build_filename("テスト商品", str(tmp_path))
    (tmp_path / base_filename).write_text("dummy")

    # 実行：同じ条件でもう一度ファイル名を作る
    second_filename = saver.build_filename("テスト商品", str(tmp_path))

    # 確認："_2"が付いた別名になる
    assert second_filename != base_filename
    assert second_filename.endswith("_2.csv")


def test_build_filepath_はdataフォルダの中のパスを返す(tmp_path, monkeypatch):
    # 準備：get_root_pathをテスト用の一時フォルダに差し替える
    monkeypatch.setattr("utils.csv_saver.get_root_path", lambda: tmp_path)
    saver = CsvSaver()

    # 実行
    filepath = saver.build_filepath("20260101_テスト.csv")

    # 確認：dataフォルダが作られ、その中のパスになっている
    assert filepath == str(tmp_path / "data" / "20260101_テスト.csv")
    assert (tmp_path / "data").is_dir()


def test_save_はサマリーと商品一覧をCSVに書き込む(tmp_path, monkeypatch):
    # 準備：get_root_pathをテスト用の一時フォルダに差し替える
    monkeypatch.setattr("utils.csv_saver.get_root_path", lambda: tmp_path)
    saver = CsvSaver()
    summary = {"min_price": 1000, "avr_price": 2000, "max_price": 3000}
    product_list = [
        {
            "price": 1000,
            "name": "商品A",
            "shop": "ショップA",
            "url": "https://example.com/a",
            "review_avg": 4.0,
            "review_count": 5,
        }
    ]

    # 実行
    filepath = saver.save("テストキーワード", summary, product_list, count=1)

    # 確認：書き込まれた内容を読み直してチェックする
    with open(filepath, "r", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))

    assert rows[1] == ["検索キーワード", "最安価格", "平均価格", "最高価格", "有効ヒット件数"]
    assert rows[2] == ["テストキーワード", "1000", "2000", "3000", "1"]
    assert rows[6] == ["1000", "商品A", "ショップA", "https://example.com/a", "4.0", "5"]
