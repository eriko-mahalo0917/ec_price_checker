# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## プロジェクト概要

楽天市場APIで商品を検索し、最安値・平均価格・最高価格を集計してCSVに保存するデスクトップツール。tkinterのポップアップでキーワードを受け取り、CLIに結果を表示し、`data/`にCSVを保存する。PyInstallerで単一exeとして配布することも想定している。

## よく使うコマンド

```bash
# 仮想環境の有効化（pytest / pyinstaller はこの中にインストール済み）
source venv/bin/activate

# 依存パッケージのインストール
pip install -r requirements.txt

# アプリの実行（開発時はこちらを使う。ソース修正がそのまま反映される）
python main.py

# テスト全体の実行
python -m pytest tests/ -v

# 1ファイルだけ実行
python -m pytest tests/test_price_stats.py -v

# 1テスト関数だけ実行
python -m pytest tests/test_price_stats.py::test_get_price_summary_は最安値平均値最高値を計算する -v

# exeの再ビルド（RakutenPriceChecker.spec を使用。onefile形式）
rm -rf build/
pyinstaller RakutenPriceChecker.spec
```

lint/formatterはこのプロジェクトに設定されていない（flake8 / black / ruff などの設定ファイルなし）。

## どこに何があるか（目的 → 場所）

- 全体のフロー制御（キーワード入力→検索→集計→保存の一本道） → `main_flow.py`
- 楽天APIへのリクエスト・レスポンス整形 → `api/rakuten_api.py`
- 検索結果のフィルタリング・価格順の並び替え → `price_tools/price_list_builder.py`
- 価格統計（最安・平均・最高）の計算 → `price_tools/price_stats.py`
- CSVの生成・保存 → `utils/csv_saver.py`
- キーワード入力・完了通知のポップアップ（tkinter） → `utils/popup.py`
- ログ設定（コンソール＋ファイル出力） → `utils/logger.py`
- 実行環境に応じたパス解決（`python`実行 / exe実行の切り替え） → `utils/path_helper.py`
- 定数・設定値（除外キーワード、CSVの見出し文言など） → `config.py`
- exeビルド設定（PyInstaller） → `RakutenPriceChecker.spec`
- テストコード → `tests/`（実行時のimport解決用に、ルートの`conftest.py`でプロジェクトルートをパスに追加している）

## アーキテクチャ上の注意点

**実行フロー**: `main.py` → `main_flow.MainFlow.run_price_check()` が全体を統括する。
`PopupManager.ask_keywords()`（キーワード入力）→ `RakutenAPI.search()`を最大5ページ分ループ → `RakutenAPI.format_product_data()`で整形 → `PriceListBuilder.filter_list()`で中古品等を除外 → `sort_by_price()`で安い順に並び替え → `PriceStats.get_price_summary()`で統計計算 → コンソール表示 → `CsvSaver.save()`でCSV保存 → 完了ポップアップ、という流れ。

**楽天APIのバージョン管理に注意**: `api/rakuten_api.py`の`search()`内のエンドポイントURLには楽天APIのバージョン日付がハードコードされている。楽天側はこのバージョンを定期的に更新しており、古いままだと`400 wrong_parameter`（`"API Configuration not found"`）エラーになる。このエラーが出たらキーの問題を疑う前に、まず https://webservice.rakuten.co.jp/documentation/ichiba-item-search で現在の最新バージョンを確認し、URLを更新する。

**`.env`は2箇所に存在しうる**: `utils/path_helper.get_root_path()`は`sys.frozen`（PyInstallerでビルドされたexeかどうか）で参照先を切り替える。`python main.py`で実行するときはプロジェクト直下の`.env`を読むが、ビルド済みexe（`dist/RakutenPriceChecker`）を実行するときは`dist/.env`を読む。この2つは別ファイルなので、キーを更新する際は両方を同期させる必要がある。`data/`の出力先も同様に、実行方法によって`data/`か`dist/data/`かが変わる。

**ビルド成果物はソースと自動で同期しない**: `RakutenPriceChecker.spec`は`COLLECT()`を使わないonefile形式でビルドしている。そのため`dist/RakutenPriceChecker`は起動のたびに内部で展開処理が走り起動が遅い。また、ソースコードを直しても再ビルドするまで`dist/`の実行ファイルには反映されない。

**テスト対象外のもの**: `utils/popup.py`（tkinter GUI）、`utils/logger.py`（ロガー設定そのもの）、`main_flow.py`（他モジュールを呼ぶだけの薄いオーケストレーション層）は意図的にテストしていない。
