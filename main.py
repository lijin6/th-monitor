import yaml
import time
import os
from datetime import datetime
from core.fetcher import DataFetcher
from core.strategy import Strategy
from utils.notifier import EmailNotifier
from utils.logger import DataLogger

class AppContext:
    """资源管家：初始化所有组件"""
    def __init__(self, config_path="config/config.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        
        self.strategy = Strategy(
            cfg['strategy'].get('p2p_buy_fee', 1.01),
            cfg['strategy'].get('p2p_sell_fee', 0.99),
            cfg['strategy'].get('bank_fee', 1.015)
        )
        self.fetcher = DataFetcher(cfg['api'].get('okx_url'), cfg['api'].get('fiat_url'))
        self.notifier = EmailNotifier(cfg['smtp'].get('server'), cfg['smtp'].get('port'))
        self.logger = DataLogger() # 新增日志组件
        
        self.interval = cfg['monitor'].get('check_interval', 300)
        self.target_rate = cfg['monitor'].get('target_rate', 4.75)

def print_dashboard(ctx, raw_data, analysis):
    """终端实时看板展示"""
    now = datetime.now()
    rates = analysis['rates']
    best = analysis['best_route']
    mid_rate = raw_data['thb'] / raw_data['cny']
    
    print(f"\n{'='*65}")
    print(f"Time: {now.strftime('%Y-%m-%d %H:%M:%S')} | Target: {ctx.target_rate}")
    print(f"{'-'*65}")
    print(f"Market: 1 USD = {raw_data['cny']:.4f} CNY | {raw_data['thb']:.2f} THB")
    print(f"USDT:   1 USDT = {raw_data['u_usd']:.4f} USD")
    print(f"Mid:    1 CNY = {mid_rate:.4f} THB (Baseline)")
    print(f"{'-'*65}")
    for key, val in rates.items():
        label = f"[{key.upper()}]"
        star = "★ BEST" if key == best else ""
        print(f"{label:<15}: {val:.4f} THB {star}")
    print(f"{'-'*65}")
    print(f"Decision: {best.upper()} | Advantage vs Bank: +{analysis['advantage_pct']:.2f}%")
    print(f"{'='*65}")

def run_monitor():
    try:
        ctx = AppContext()
    except Exception as e:
        print(f"Init Error: {e}"); return

    state = {'alerted_today': False, 'last_day': datetime.now().day}

    while True:
        try:
            now = datetime.now()
            if now.day != state['last_day']:
                state.update({'alerted_today': False, 'last_day': now.day})

            data = ctx.fetcher.fetch_all()
            analysis = ctx.strategy.analyze(data)

            if analysis:
                print_dashboard(ctx, data, analysis)
                ctx.logger.log_data(data, analysis) # 记录日志到CSV
                
                # 报警逻辑
                if analysis['rates'][analysis['best_route']] >= ctx.target_rate and not state['alerted_today']:
                    if analysis['advantage_pct'] > 1.0:
                        ctx.notifier.send_alert(analysis['rates'][analysis['best_route']], analysis['best_route'], analysis['advantage_pct'])
                        state['alerted_today'] = True
            else:
                print("Market data unavailable, retrying...")
                
        except Exception as e:
            print(f"Runtime error: {e}")
        
        time.sleep(ctx.interval)

if __name__ == "__main__":
    run_monitor()