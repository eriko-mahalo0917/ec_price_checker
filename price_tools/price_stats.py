import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),"../")))
#自作
from utils.logger import SimpleLogger

###############################################
class PriceStats:
    def __init__(self):
        self.logger_setup = SimpleLogger()
        self.logger = self.logger_setup.get_logger()
        
    # -----------------------
    # 1つ目のフロー
    # 最安値などの統計を計算する
    # データがない場合は空辞書を返す
    # -----------------------
    #引数名は共通にしてフィルター済みでも未処理でも並び替えれるようにしている
    def get_price_summary(self, product_data_list: list[dict]) -> dict:
        #データがない場合
        if not product_data_list:
            self.logger.info("統計計算対象の商品はありません")
            return {}
            
        self.logger.info("価格サマリーの作成を開始します")
        #平均計算用に価格だけのリストを作る->リスト内包表記
        prices = [item["price"] for item in product_data_list]
        
        #統計デーを計算して辞書にまとめる
        price_summary = {
            "min_price": min(prices),
            "max_price": max(prices),
            #//は切り捨てで結果を返す
            "avr_price": sum(prices) // len(prices),
        }
        self.logger.info(f"統計：最安値={price_summary['min_price']}円\n 平均={price_summary['avr_price']}円 \n 最高値={price_summary['max_price']}円 ")
        return price_summary

    # -----------------------
    # 価格変動率の計算
    # -----------------------
    def calculate_price_change_rate(self, previous_price: float, current_price: float) -> float:
        """
        前回の価格と今回の価格から、価格変動率（%）を計算する。

        Args:
            previous_price: 前回の価格
            current_price: 今回の価格

        Returns:
            価格変動率（%）。値上げならプラス、値下げならマイナスになる。
            例：20%値上げなら 20.0、20%値下げなら -20.0

        Raises:
            ValueError: previous_price または current_price が0以下の場合
        """
        self.logger.info(f"価格変動率の計算を開始します：previous_price={previous_price}円, current_price={current_price}円")

        if previous_price <= 0:
            self.logger.error(f"previous_priceは0より大きい必要があります：{previous_price}")
            raise ValueError(f"previous_priceは0より大きい必要があります：{previous_price}")
        if current_price <= 0:
            self.logger.error(f"current_priceは0より大きい必要があります：{current_price}")
            raise ValueError(f"current_priceは0より大きい必要があります：{current_price}")

        #(今の価格-前回の価格)÷前回の価格×100　→　値下げはマイナス、値上げはプラスになる
        rate = round((current_price - previous_price) / previous_price * 100, 1)
        self.logger.info(f"価格変動率：{rate}%")
        return rate
