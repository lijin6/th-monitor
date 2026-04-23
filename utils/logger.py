import csv
import os
from datetime import datetime

class DataLogger:
    def __init__(self, folder="logs", filename="exchange_history.csv"):
        self.filepath = os.path.join(folder, filename)
        if not os.path.exists(folder):
            os.makedirs(folder)
        
        # 如果文件不存在，初始化表头
        if not os.path.exists(self.filepath):
            with open(self.filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Timestamp", "USD_CNY", "USD_THB", "USDT_USD", 
                    "Mid_Rate", "USDT_Pay", "USDT_Cash", "Bank_Direct", 
                    "Best_Route", "Advantage_Pct"
                ])

    def log_data(self, raw_data, analysis):
        """将单次抓取和分析结果写入CSV"""
        try:
            usd_cny = raw_data['cny']
            usd_thb = raw_data['thb']
            u_usd = raw_data['u_usd']
            mid_rate = usd_thb / usd_cny if usd_cny else 0
            
            rates = analysis['rates']
            
            with open(self.filepath, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    round(usd_cny, 4),
                    round(usd_thb, 4),
                    round(u_usd, 4),
                    round(mid_rate, 4),
                    round(rates['usdt_pay'], 4),
                    round(rates['usdt_cash'], 4),
                    round(rates['bank_direct'], 4),
                    analysis['best_route'],
                    round(analysis['advantage_pct'], 2)
                ])
        except Exception as e:
            print(f"Log writing error: {e}")