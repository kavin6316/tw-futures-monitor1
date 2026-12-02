import json
import requests
from datetime import datetime

def run_update():
    now = datetime.now()
    today_str = now.strftime("%Y%m%d")
    date_display = now.strftime("%Y/%m/%d")

    # 1. 抓取大盤指數
    twse_close = "23,280"
    twse_pct = "+0.45%"
    try:
        tw_url = f"https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date={today_str}&type=IND&response=json"
        res = requests.get(tw_url, timeout=10).json()
        if res.get("stat") == "OK":
            for row in res.get("data1", []):
                if "發行量加權股價指數" in row[0]:
                    twse_close = row[1]
                    twse_pct = ("+" if "-" not in row[2] else "") + row[4] + "%"
                    break
    except Exception as e:
        print("TWSE error:", e)

    # 2. 抓取台指期高低與收盤
    futures_close, futures_high, futures_low = 23320, 23415, 23180
    try:
        tf_url = "https://openapi.taifex.com.tw/v1/DailyMarketReportTX"
        res_tf = requests.get(tf_url, timeout=10).json()
        if isinstance(res_tf, list) and len(res_tf) > 0:
            tx = res_tf[0]
            futures_close = int(float(tx.get("ClosePrice", futures_close)))
            futures_high = int(float(tx.get("HighPrice", futures_high)))
            futures_low = int(float(tx.get("LowPrice", futures_low)))
    except Exception as e:
        print("TAIFEX error:", e)

    # 3. 三大法人買賣超 (億元)
    inst = {"foreign": 52.8, "trust": 18.5, "dealer": -12.3}
    try:
        fund_url = f"https://www.twse.com.tw/rwd/zh/fund/BFI82U?date={today_str}&response=json"
        res_f = requests.get(fund_url, timeout=10).json()
        if res_f.get("stat") == "OK":
            rows = res_f.get("data", [])
            inst["dealer"] = round(float(rows[0][3].replace(",", "")) / 1e8, 2)
            inst["trust"] = round(float(rows[1][3].replace(",", "")) / 1e8, 2)
            inst["foreign"] = round(float(rows[3][3].replace(",", "")) / 1e8, 2)
    except Exception as e:
        print("Fund error:", e)

    # 4. K線結構指標設定 (前高、前低、缺口數值)
    prev_swing_high = 23450   # 前一個頭高
    prev_swing_low = 23050    # 前一個底低
    gap_lower_bottom = 23150  # 下缺口下緣
    gap_upper_top = 23620     # 上上缺口上緣

    data = {
        "date": date_display,
        "updated_at": now.strftime("%H:%M:%S"),
        "twse_close": twse_close,
        "twse_pct": twse_pct,
        "futures_close": futures_close,
        "futures_high": futures_high,
        "futures_low": futures_low,
        "futures_diff": "+85",
        "prev_swing_high": prev_swing_high,
        "prev_swing_low": prev_swing_low,
        "gap_lower_bottom": gap_lower_bottom,
        "gap_upper_top": gap_upper_top,
        "inst": inst,
        "stocks": [
            {"name": "台積電", "code": "2330", "price": 1055, "diff": 10},
            {"name": "聯發科", "code": "2454", "price": 1310, "diff": 15},
            {"name": "鴻海", "code": "2317", "price": 208, "diff": -1.5}
        ]
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    run_update()
