import requests

class DataFetcher:
    def __init__(self, okx_url, fiat_url):
        self.okx_url = okx_url
        self.fiat_url = fiat_url
        self.backup_sources = [
            "https://open.er-api.com/v6/latest/USD",
            "https://api.exchangerate-api.com/v4/latest/USD"
        ]

    def fetch_all(self):
        data = {"u_usd": 1.0, "cny": None, "thb": None}
        try:
            u_res = requests.get(f"{self.okx_url}/api/v5/market/index-tickers?instId=USDT-USD", timeout=8).json()
            if u_res.get('code') == '0':
                data["u_usd"] = float(u_res['data'][0]['idxPx'])
        except: pass

        sources = [self.fiat_url] + self.backup_sources
        for url in sources:
            try:
                res = requests.get(url, timeout=8).json()
                rates = res.get('rates', {})
                cny, thb = rates.get('CNY'), rates.get('THB')
                if cny and thb:
                    data.update({"cny": float(cny), "thb": float(thb)})
                    break
            except: continue
        return data