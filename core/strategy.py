class Strategy:
    def __init__(self, p2p_buy_fee, p2p_sell_fee, bank_fee):
        self.p2p_buy_fee = p2p_buy_fee
        self.p2p_sell_fee = p2p_sell_fee
        self.bank_fee = bank_fee

    def analyze(self, data):
        if not data["cny"] or not data["thb"]: return None
        u_usd, usd_cny, usd_thb = data["u_usd"], data["cny"], data["thb"]

        cost_usdt_buy = u_usd * usd_cny * self.p2p_buy_fee
        
        results = {
            "usdt_pay": (u_usd * usd_thb) / cost_usdt_buy,
            "usdt_cash": (u_usd * usd_thb * self.p2p_sell_fee) / cost_usdt_buy,
            "bank_direct": (usd_thb / usd_cny) / self.bank_fee
        }
        
        best = max(results, key=results.get)
        adv = (results[best] - results['bank_direct']) / results['bank_direct'] * 100
        return {"rates": results, "best_route": best, "advantage_pct": adv}