import json
import math
import os
import time
import yfinance as yf

TW_NAME_MAP = {
    "2330.TW": "台積電", "2317.TW": "鴻海", "2454.TW": "聯發科", "2308.TW": "台達電", "2881.TW": "富邦金",
    "2882.TW": "國泰金", "2412.TW": "中華電", "2891.TW": "中信金", "3711.TW": "日月光投控", "1301.TW": "台塑",
    "2002.TW": "中鋼", "2886.TW": "兆豐金", "5880.TW": "合庫金", "1216.TW": "統一", "2912.TW": "統一超",
    "2884.TW": "玉山金", "5871.TW": "中租-KY", "3034.TW": "聯詠", "2357.TW": "華碩", "2382.TW": "廣達",
    "3231.TW": "緯創", "2211.TW": "長榮鋼", "1101.TW": "台泥", "1227.TW": "佳格", "1402.TW": "遠東新",
    "2603.TW": "長榮", "2609.TW": "陽明", "2615.TW": "萬海", "2880.TW": "華南金", "2883.TW": "凱基金",
    "2885.TW": "元大金", "2887.TW": "台新新光金", "2892.TW": "第一金", "3045.TW": "台灣大", "3702.TW": "大聯大",
    "4904.TW": "遠傳", "5876.TW": "上海商銀", "6505.TW": "台塑化", "9910.TW": "豐泰", "2345.TW": "智邦",
    "2379.TW": "瑞昱", "3008.TW": "大立光", "5347.TW": "世界", "6669.TW": "緯穎", "8046.TW": "南電",
    "2408.TW": "南亞科", "3037.TW": "欣興", "3661.TW": "世芯-KY", "6415.TW": "矽力-KY",
    "1303.TW": "南亞", "2303.TW": "聯電", "2383.TW": "台光電", "3017.TW": "奇鋐", "2327.TW": "國巨*",
    "2890.TW": "永豐金", "3443.TW": "創意", "2360.TW": "致茂", "2301.TW": "光寶科", "3653.TW": "健策",
    "6446.TW": "藥華藥", "2059.TW": "川湖", "2344.TW": "華邦電", "2368.TW": "金像電", "4958.TW": "臻鼎-KY",
    "3665.TW": "貿聯-KY", "2395.TW": "研華", "2449.TW": "京元電子", "7769.TW": "鴻勁"
}

ETF_HOLDINGS_CONFIG = {
    "0050.TW": {
        "symbol": "0050", "name": "元大台灣50", "sector": "ETF - 市值型",
        "holdings": [
            ("2330.TW", 58.92), ("2454.TW", 6.42), ("2317.TW", 2.99), ("2308.TW", 2.27), ("3711.TW", 2.01),
            ("2891.TW", 1.44), ("2881.TW", 1.38), ("1303.TW", 1.38), ("2303.TW", 1.20), ("2882.TW", 1.16),
            ("2383.TW", 1.11), ("3037.TW", 0.97), ("3017.TW", 0.96), ("2887.TW", 0.96), ("2885.TW", 0.82),
            ("2382.TW", 0.78), ("2345.TW", 0.78), ("2884.TW", 0.75), ("2412.TW", 0.70), ("2886.TW", 0.69),
            ("2357.TW", 0.63), ("2327.TW", 0.61), ("2890.TW", 0.61), ("2883.TW", 0.59), ("3443.TW", 0.59),
            ("3231.TW", 0.54), ("6669.TW", 0.51), ("2892.TW", 0.51), ("2880.TW", 0.50), ("2360.TW", 0.47),
            ("3008.TW", 0.46), ("2408.TW", 0.46), ("2301.TW", 0.45), ("3653.TW", 0.44), ("6446.TW", 0.43),
            ("1216.TW", 0.43), ("2059.TW", 0.40), ("2344.TW", 0.37), ("2368.TW", 0.34), ("4958.TW", 0.33),
            ("5880.TW", 0.33), ("3665.TW", 0.31), ("2603.TW", 0.31), ("2395.TW", 0.30), ("2449.TW", 0.25),
            ("7769.TW", 0.22), ("8046.TW", 0.22), ("4904.TW", 0.21), ("3045.TW", 0.20), ("6505.TW", 0.11)
        ]
    },
    "009800.TW": {
        "symbol": "009800", "name": "中信NASDAQ", "sector": "ETF - 美股科技",
        "holdings": [
            ("AAPL", 8.9), ("NVDA", 8.5), ("MSFT", 8.1), ("AMZN", 5.6), ("AVGO", 4.8),
            ("META", 4.6), ("TSLA", 3.8), ("GOOGL", 4.9), ("COST", 2.7), ("NFLX", 2.4),
            ("AMD", 1.8), ("PEP", 1.5), ("LIN", 1.5), ("CSCO", 1.5), ("TMUS", 1.5),
            ("ADBE", 1.4), ("QCOM", 1.3), ("TXN", 1.2), ("INTU", 1.2), ("ISRG", 1.2),
            ("AMAT", 1.1), ("AMGN", 1.1), ("BKNG", 1.0), ("MU", 0.9), ("LRCX", 0.8)
        ]
    },
    "009815.TWO": {
        "symbol": "009815", "name": "大華美國MAG7+", "sector": "ETF - 美股科技", "fallback_price": 10.0,
        "holdings": [
            ("AAPL", 16.55), ("NVDA", 12.66), ("MSFT", 12.04), ("GOOGL", 9.79), ("AMZN", 8.30),
            ("TSM", 5.44), ("TSLA", 4.87), ("META", 4.69), ("AVGO", 4.59), ("MU", 2.50),
            ("AMD", 2.31), ("ASML", 1.65), ("PLTR", 1.11), ("CSCO", 1.08), ("PANW", 0.90),
            ("AMAT", 0.86), ("TXN", 0.83), ("LRCX", 0.82), ("INTC", 0.77), ("NFLX", 0.75),
            ("IBM", 0.68), ("DIS", 0.65), ("CRWD", 0.65), ("SAP", 0.62), ("ORCL", 0.61),
            ("KLAC", 0.60), ("ADI", 0.58), ("QCOM", 0.56), ("CRM", 0.46), ("BKNG", 0.35)
        ]
    },
    "00830.TW": {
        "symbol": "00830", "name": "國泰費城半導體", "sector": "ETF - 半導體",
        "holdings": [
            ("NVDA", 11.5), ("AVGO", 9.8), ("AMD", 7.6), ("QCOM", 6.8), ("TXN", 6.2),
            ("AMAT", 5.4), ("MU", 4.8), ("LRCX", 4.6), ("ADI", 4.5), ("KLAC", 4.3),
            ("INTC", 4.1), ("TSM", 4.0), ("ASML", 3.6), ("MRVL", 3.5), ("NXPI", 3.4),
            ("MCHP", 2.9), ("ON", 2.3), ("MPWR", 2.2), ("TER", 1.6), ("SWKS", 1.4)
        ]
    },
    "SPYM": {
        "symbol": "SPYM", "name": "SPDR S&P 500 迷你 ETF", "sector": "ETF - 美股大盤",
        "holdings": [
            ("AAPL", 7.1), ("NVDA", 6.8), ("MSFT", 6.3), ("AMZN", 3.8), ("META", 2.6),
            ("GOOGL", 3.7), ("TSLA", 1.9), ("BRK-B", 1.7), ("AVGO", 1.7), ("JPM", 1.4),
            ("LLY", 1.4), ("UNH", 1.2), ("XOM", 1.1), ("V", 1.1), ("MA", 0.9),
            ("COST", 0.9), ("HD", 0.8), ("PG", 0.8), ("WMT", 0.8), ("JNJ", 0.8),
            ("NFLX", 0.7), ("BAC", 0.7), ("ABBV", 0.7), ("CRM", 0.7), ("CVX", 0.6)
        ]
    },
    "QQQM": {
        "symbol": "QQQM", "name": "Invesco NASDAQ 100", "sector": "ETF - 美股科技",
        "holdings": [
            ("AAPL", 8.9), ("NVDA", 8.5), ("MSFT", 8.1), ("AMZN", 5.6), ("AVGO", 4.8),
            ("META", 4.6), ("TSLA", 3.8), ("GOOGL", 4.9), ("COST", 2.7), ("NFLX", 2.4),
            ("AMD", 1.8), ("PEP", 1.5), ("LIN", 1.5), ("CSCO", 1.5), ("TMUS", 1.5),
            ("ADBE", 1.4), ("QCOM", 1.3), ("TXN", 1.2), ("INTU", 1.2), ("ISRG", 1.2),
            ("AMAT", 1.1), ("AMGN", 1.1), ("BKNG", 1.0), ("MU", 0.9), ("LRCX", 0.8)
        ]
    },
    "SOXX": {
        "symbol": "SOXX", "name": "iShares 半導體 ETF", "sector": "ETF - 半導體",
        "holdings": [
            ("NVDA", 9.2), ("AVGO", 8.8), ("AMD", 7.4), ("QCOM", 6.5), ("TXN", 6.1),
            ("AMAT", 5.1), ("MU", 4.7), ("LRCX", 4.5), ("ADI", 4.4), ("KLAC", 4.2),
            ("INTC", 4.0), ("TSM", 4.0), ("MRVL", 3.7), ("NXPI", 3.5), ("ASML", 3.4),
            ("MCHP", 3.0), ("ON", 2.4), ("MPWR", 2.3), ("TER", 1.7), ("SWKS", 1.5)
        ]
    }
}

US_BASE_TICKERS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA",
    "BRK-B", "UNH", "JNJ", "JPM", "V", "XOM", "PG", "MA",
    "COST", "HD", "AVGO", "LLY", "NFLX", "AMD", "ABBV", "CRM",
    "BAC", "CVX", "MRK", "PEP", "ADBE", "TMO", "ACN",
    "MCD", "CSCO", "ABT", "LIN", "WMT", "DHR", "DIS", "VZ",
    "INTC", "QCOM", "TXN", "AMGN", "IBM", "NOW", "PFE", "INTU",
    "TMUS", "ISRG", "AMAT", "BKNG", "MU", "LRCX", "ADI", "KLAC",
    "TSM", "ASML", "MRVL", "NXPI", "MCHP", "ON", "MPWR", "TER", "SWKS"
]

ETF_COMP_TICKERS = [
    comp for cfg in ETF_HOLDINGS_CONFIG.values()
    for comp, _ in cfg["holdings"]
    if not comp.endswith(".TW")
]

TICKERS = list(dict.fromkeys(list(TW_NAME_MAP.keys()) + US_BASE_TICKERS + ETF_COMP_TICKERS + list(ETF_HOLDINGS_CONFIG.keys())))

SEMI_AND_TECH_TW = {
    "2330.TW", "2317.TW", "2454.TW", "2308.TW", "3711.TW", "3034.TW",
    "2357.TW", "2382.TW", "3231.TW", "3702.TW", "2345.TW", "2379.TW",
    "3008.TW", "5347.TW", "6669.TW", "8046.TW", "2408.TW", "3037.TW",
    "3661.TW", "6415.TW", "2383.TW", "3017.TW", "2327.TW", "3443.TW",
    "2360.TW", "2301.TW", "3653.TW", "2059.TW", "2344.TW", "2368.TW",
    "4958.TW", "3665.TW", "2395.TW", "2449.TW", "7769.TW"
}

FIN_TICKERS = {
    "2881.TW", "2882.TW", "2891.TW", "2886.TW", "5880.TW", "2884.TW",
    "5871.TW", "2880.TW", "2883.TW", "2885.TW", "2887.TW", "2892.TW",
    "5876.TW", "2890.TW", "BRK-B", "JPM", "V", "MA", "BAC"
}

SECTOR_PE_BENCHMARK = {
    "半導體與科技": 24.0, "金融保險": 13.0, "傳統與航運": 14.0, "醫療保健": 22.0,
    "消費與零售": 23.0, "能源與工業": 18.0, "電訊與公用": 16.0, "其他": 18.0
}

SECTOR_PB_BENCHMARK = {
    "半導體與科技": 4.2, "金融保險": 1.35, "傳統與航運": 1.5, "醫療保健": 4.0,
    "消費與零售": 5.0, "能源與工業": 2.4, "電訊與公用": 2.2, "其他": 2.5
}


def _extract_positive_number(val):
    try:
        if val is None or isinstance(val, bool):
            return None
        num = float(val)
        if math.isfinite(num) and num > 0:
            return num
    except Exception:
        pass
    return None


def _extract_number(val):
    try:
        if val is None or isinstance(val, bool):
            return None
        num = float(val)
        if math.isfinite(num):
            return num
    except Exception:
        pass
    return None


def compute_technical_indicators(hist):
    empty = {
        "ma5": None, "ma20": None, "ma60": None, "ma240": None,
        "rsi14": None, "bias60": None, "kd_k": None, "kd_d": None,
        "tech_signal": "資料不足", "tech_score": 0, "history": []
    }
    if hist is None or hist.empty or "Close" not in hist.columns:
        return empty

    closes = hist["Close"].dropna()
    if len(closes) < 10:
        return empty

    highs = hist["High"].reindex(closes.index).ffill() if "High" in hist.columns else closes
    lows = hist["Low"].reindex(closes.index).ffill() if "Low" in hist.columns else closes
    opens = hist["Open"].reindex(closes.index).ffill() if "Open" in hist.columns else closes
    volumes = hist["Volume"].reindex(closes.index).fillna(0) if "Volume" in hist.columns else None

    def sma(series, window):
        if len(series) < window:
            return None
        return float(series.rolling(window).mean().iloc[-1])

    ma5 = sma(closes, 5)
    ma20 = sma(closes, 20)
    ma60 = sma(closes, 60)
    ma240 = sma(closes, 240)

    # 先計算整條均線序列，避免在迴圈內重複計算
    ma20_series = closes.rolling(20).mean()
    ma60_series = closes.rolling(60).mean()
    ma240_series = closes.rolling(240).mean()

    # RSI(14) Wilder smoothing
    delta = closes.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = gain / loss.replace(0, float("nan"))
    rsi_series = 100 - (100 / (1 + rs))
    rsi14 = _extract_number(rsi_series.iloc[-1])

    current_close = float(closes.iloc[-1])
    bias60 = round(((current_close - ma60) / ma60) * 100, 2) if (ma60 and ma60 > 0) else None

    # KD (9, 3, 3)
    kd_k = kd_d = prev_k = prev_d = None
    if len(closes) >= 12:
        low_min = lows.rolling(9).min()
        high_max = highs.rolling(9).max()
        rsv = ((closes - low_min) / (high_max - low_min).replace(0, float("nan"))) * 100
        rsv = rsv.fillna(50.0)
        k_vals, d_vals = [], []
        k_curr, d_curr = 50.0, 50.0
        for val in rsv:
            k_curr = (2 / 3) * k_curr + (1 / 3) * float(val)
            d_curr = (2 / 3) * d_curr + (1 / 3) * k_curr
            k_vals.append(k_curr)
            d_vals.append(d_curr)
        kd_k = round(k_vals[-1], 2)
        kd_d = round(d_vals[-1], 2)
        if len(k_vals) >= 2:
            prev_k, prev_d = k_vals[-2], d_vals[-2]

    # 技術訊號與分數 (-2 ~ +2)
    score = 0
    signal = "盤整"
    golden_cross = (
        prev_k is not None and prev_d is not None and kd_k is not None and kd_d is not None
        and prev_k <= prev_d and kd_k > kd_d and kd_k < 65
    )

    if ma5 and ma20 and ma60 and current_close > ma5 > ma20 > ma60:
        signal = "多頭排列"
        score = 2
    elif golden_cross:
        signal = "黃金交叉"
        score = 2
    elif rsi14 is not None and rsi14 <= 30:
        signal = "超賣反彈"
        score = 1
    elif ma20 and abs(current_close - ma20) / ma20 <= 0.025 and (ma60 is None or current_close >= ma60 * 0.98):
        signal = "回測月線"
        score = 1
    elif rsi14 is not None and rsi14 >= 75:
        signal = "超買警戒"
        score = -1
    elif ma20 and ma60 and current_close < ma20 < ma60:
        signal = "空頭排列"
        score = -2

    # 近 250 個交易日完整 OHLCV 與均線（供 Lightweight Charts 縮放與繪製成交量副圖）
    tail_idx = closes.tail(250).index
    history_points = []
    for idx_dt in tail_idx:
        c = _extract_positive_number(closes.get(idx_dt))
        if c is None:
            continue
        o = _extract_positive_number(opens.get(idx_dt)) or c
        h = _extract_positive_number(highs.get(idx_dt)) or max(o, c)
        l = _extract_positive_number(lows.get(idx_dt)) or min(o, c)
        v = _extract_number(volumes.get(idx_dt)) if volumes is not None else 0
        v_int = int(max(0, v)) if v is not None else 0

        m20_val = _extract_positive_number(ma20_series.get(idx_dt))
        m60_val = _extract_positive_number(ma60_series.get(idx_dt))
        m240_val = _extract_positive_number(ma240_series.get(idx_dt))

        history_points.append({
            "date": idx_dt.strftime("%Y-%m-%d"),
            "open": round(o, 2),
            "high": round(h, 2),
            "low": round(l, 2),
            "close": round(c, 2),
            "volume": v_int,
            "ma20": round(m20_val, 2) if m20_val is not None else None,
            "ma60": round(m60_val, 2) if m60_val is not None else None,
            "ma240": round(m240_val, 2) if m240_val is not None else None,
        })

    return {
        "ma5": round(ma5, 2) if ma5 else None,
        "ma20": round(ma20, 2) if ma20 else None,
        "ma60": round(ma60, 2) if ma60 else None,
        "ma240": round(ma240, 2) if ma240 else None,
        "rsi14": round(rsi14, 2) if rsi14 is not None else None,
        "bias60": bias60,
        "kd_k": kd_k,
        "kd_d": kd_d,
        "tech_signal": signal,
        "tech_score": score,
        "history": history_points,
    }


def build_combo_signal(upside_percent, tech_score, rsi14):
    val_score = 2 if upside_percent >= 25 else (1 if upside_percent >= 10 else (-1 if upside_percent <= -15 else 0))
    if val_score >= 1 and (tech_score >= 1 or (rsi14 is not None and rsi14 <= 35)):
        return "雙重買點"
    if val_score >= 1 and tech_score >= 0:
        return "基本面偏多"
    if val_score <= -1 and tech_score <= 0:
        return "估值偏高"
    if tech_score <= -1 and (rsi14 is not None and rsi14 >= 75):
        return "過熱警戒"
    return "中性觀察"


def get_etf_current_price(etf, info=None, hist=None):
    info_dict = info if isinstance(info, dict) else {}
    for key in ("currentPrice", "regularMarketPrice", "navPrice", "previousClose", "regularMarketPreviousClose", "open"):
        price = _extract_positive_number(info_dict.get(key))
        if price is not None:
            return round(price, 2)

    try:
        fast = getattr(etf, "fast_info", None)
        if fast is not None:
            for key in ("lastPrice", "regularMarketPreviousClose", "previousClose"):
                raw_val = fast.get(key) if hasattr(fast, "get") else getattr(fast, key, None)
                price = _extract_positive_number(raw_val)
                if price is not None:
                    return round(price, 2)
    except Exception:
        pass

    if hist is not None and not hist.empty and "Close" in hist.columns:
        closes = hist["Close"].dropna()
        if not closes.empty:
            price = _extract_positive_number(closes.iloc[-1])
            if price is not None:
                return round(price, 2)

    return None


def map_sector(info, ticker_symbol):
    if ticker_symbol in FIN_TICKERS:
        return "金融保險"
    raw_sector = (info.get("sector") or "").lower()
    raw_industry = (info.get("industry") or "").lower()
    if (
        "technology" in raw_sector or "semiconductor" in raw_industry
        or "electronic" in raw_industry or (ticker_symbol.endswith(".TW") and ticker_symbol in SEMI_AND_TECH_TW)
    ):
        return "半導體與科技"
    if "health" in raw_sector or "pharma" in raw_industry or "biotech" in raw_industry:
        return "醫療保健"
    if "consumer" in raw_sector or "retail" in raw_industry or ticker_symbol in {"1216.TW", "2912.TW", "1227.TW", "9910.TW"}:
        return "消費與零售"
    if "energy" in raw_sector or "utilit" in raw_sector or "communication" in raw_sector or ticker_symbol in {"2412.TW", "3045.TW", "4904.TW", "6505.TW"}:
        return "電訊與公用"
    if ticker_symbol.endswith(".TW"):
        return "傳統與航運"
    return "能源與工業"


def get_display_name(info, ticker_symbol):
    if ticker_symbol in TW_NAME_MAP:
        return TW_NAME_MAP[ticker_symbol]
    if ticker_symbol in ETF_HOLDINGS_CONFIG:
        return ETF_HOLDINGS_CONFIG[ticker_symbol]["name"]
    return info.get("shortName") or info.get("longName") or ticker_symbol


def get_clean_symbol(ticker_symbol):
    if ticker_symbol in ETF_HOLDINGS_CONFIG:
        return ETF_HOLDINGS_CONFIG[ticker_symbol]["symbol"]
    return ticker_symbol[:-3] if ticker_symbol.endswith(".TW") else ticker_symbol


def _clamp_ratio(val, current_price, low_mult=0.45, high_mult=2.2):
    if val is None or current_price is None or current_price <= 0:
        return None
    if val < current_price * low_mult or val > current_price * high_mult:
        return None
    return round(val, 2)


def calculate_stock_models(info, current_price, sector):
    models = {}
    used_labels = []

    eps = _extract_number(info.get("trailingEps"))
    fwd_eps = _extract_number(info.get("forwardEps"))
    target_eps = fwd_eps if (fwd_eps is not None and fwd_eps > 0) else (eps if (eps is not None and eps > 0) else None)

    pe_bench = SECTOR_PE_BENCHMARK.get(sector, 18.0)
    if target_eps is not None:
        pe_val = _clamp_ratio(target_eps * pe_bench, current_price)
        if pe_val is not None:
            models["pe_multiples"] = pe_val
            used_labels.append("PE")

    bvps = _extract_number(info.get("bookValue"))
    pb_bench = SECTOR_PB_BENCHMARK.get(sector, 2.5)
    if bvps is not None and bvps > 0:
        pb_val = _clamp_ratio(bvps * pb_bench, current_price)
        if pb_val is not None:
            models["pb_multiples"] = pb_val
            used_labels.append("PB")

    fcf = _extract_number(info.get("freeCashflow"))
    shares = _extract_positive_number(info.get("sharesOutstanding"))
    growth = _extract_number(info.get("earningsGrowth")) or _extract_number(info.get("revenueGrowth"))
    g = max(-0.05, min(0.18, growth if growth is not None else 0.06))
    discount_rate = 0.095

    if fcf is not None and fcf > 0 and shares is not None:
        fcf_per_share = fcf / shares
        pv_sum = 0.0
        proj = fcf_per_share
        for year in range(1, 6):
            proj *= (1.0 + g)
            pv_sum += proj / ((1.0 + discount_rate) ** year)
        terminal_g = 0.025
        terminal_val = (proj * (1.0 + terminal_g)) / max(0.03, discount_rate - terminal_g)
        dcf_val = _clamp_ratio(pv_sum + terminal_val / ((1.0 + discount_rate) ** 5), current_price)
        if dcf_val is not None:
            models["dcf_5yr"] = dcf_val
            used_labels.append("DCF")

    div_rate = _extract_positive_number(info.get("dividendRate"))
    if div_rate is not None:
        ddm_g = max(0.01, min(0.07, g * 0.6))
        req_return = max(ddm_g + 0.025, 0.085)
        ddm_val = _clamp_ratio((div_rate * (1.0 + ddm_g)) / (req_return - ddm_g), current_price)
        if ddm_val is not None:
            models["ddm_model"] = ddm_val
            used_labels.append("DDM")

    rev_per_share = _extract_positive_number(info.get("revenuePerShare"))
    if rev_per_share is not None:
        ps_bench = 3.5 if sector == "半導體與科技" else 1.8
        ev_sales_val = _clamp_ratio(rev_per_share * ps_bench, current_price)
        if ev_sales_val is not None:
            models["ev_sales"] = ev_sales_val
            used_labels.append("PS")

    analyst_target = _extract_positive_number(info.get("targetMeanPrice")) or _extract_positive_number(info.get("targetMedianPrice"))
    target_val = _clamp_ratio(analyst_target, current_price)
    if target_val is not None:
        models["analyst_target"] = target_val
        used_labels.append("分析師目標")

    fair_value = round(sum(models.values()) / len(models), 2) if models else round(current_price, 2)
    if not models:
        used_labels.append("現價基準")

    confidence = "高" if len(used_labels) >= 4 else ("中" if len(used_labels) >= 2 else "低")
    upside_percent = round(((fair_value - current_price) / current_price) * 100, 2) if current_price > 0 else 0.0
    return fair_value, upside_percent, confidence, models, " / ".join(used_labels)


def fetch_all_market_data():
    raw_items = {}

    for idx, ticker_symbol in enumerate(TICKERS):
        try:
            ticker_obj = yf.Ticker(ticker_symbol)
            info = {}
            try:
                raw_info = ticker_obj.info
                if isinstance(raw_info, dict):
                    info = raw_info
            except Exception:
                info = {}

            hist = None
            try:
                # 改為抓取 2 年資料，確保能完整計算近一年的 MA240 年線
                hist = ticker_obj.history(period="2y")
            except Exception:
                hist = None

            price = get_etf_current_price(ticker_obj, info, hist)
            if price is None and ticker_symbol in ETF_HOLDINGS_CONFIG:
                price = _extract_positive_number(ETF_HOLDINGS_CONFIG[ticker_symbol].get("fallback_price"))

            tech = compute_technical_indicators(hist)
            raw_items[ticker_symbol] = {"price": price, "info": info, "tech": tech}
        except Exception as exc:
            print(f"[WARN] Failed to fetch {ticker_symbol}: {exc}")
            fallback_p = _extract_positive_number(ETF_HOLDINGS_CONFIG[ticker_symbol].get("fallback_price")) if ticker_symbol in ETF_HOLDINGS_CONFIG else None
            raw_items[ticker_symbol] = {"price": fallback_p, "info": {}, "tech": compute_technical_indicators(None)}

        if (idx + 1) % 15 == 0:
            time.sleep(0.5)

    results = []
    stock_by_yf_ticker = {}

    for ticker_symbol in TICKERS:
        if ticker_symbol in ETF_HOLDINGS_CONFIG:
            continue

        entry = raw_items.get(ticker_symbol, {})
        price = entry.get("price")
        info = entry.get("info", {})
        tech = entry.get("tech", {})
        if price is None or price <= 0:
            continue

        sector = map_sector(info, ticker_symbol)
        fair_value, upside_percent, confidence, models, models_used_str = calculate_stock_models(info, price, sector)
        combo_signal = build_combo_signal(upside_percent, tech.get("tech_score", 0), tech.get("rsi14"))

        item_obj = {
            "symbol": get_clean_symbol(ticker_symbol),
            "raw_ticker": ticker_symbol,
            "name": get_display_name(info, ticker_symbol),
            "sector": sector,
            "current_price": round(price, 2),
            "fair_value": fair_value,
            "upside_percent": upside_percent,
            "confidence": confidence,
            "models": models,
            "models_used": models_used_str,
            "combo_signal": combo_signal,
            **tech,
        }
        results.append(item_obj)
        stock_by_yf_ticker[ticker_symbol] = item_obj

    etf_items = []
    for etf_ticker, cfg in ETF_HOLDINGS_CONFIG.items():
        etf_entry = raw_items.get(etf_ticker, {})
        etf_price = etf_entry.get("price")
        if etf_price is None or etf_price <= 0:
            continue

        tech = etf_entry.get("tech", {})
        holdings = cfg.get("holdings", [])
        total_weight = sum(w for _, w in holdings if w and w > 0)
        covered_weight = weighted_upside_sum = 0.0
        matched_count = 0

        for comp_ticker, weight in holdings:
            w = _extract_positive_number(weight)
            if w is None:
                continue
            comp_item = stock_by_yf_ticker.get(comp_ticker)
            if comp_item and comp_item.get("current_price", 0) > 0:
                covered_weight += w
                weighted_upside_sum += w * comp_item.get("upside_percent", 0.0)
                matched_count += 1

        if covered_weight > 0:
            implied_upside = weighted_upside_sum / covered_weight
            etf_fair_value = round(etf_price * (1.0 + implied_upside / 100.0), 2)
            etf_upside = round(((etf_fair_value - etf_price) / etf_price) * 100.0, 2)
            denom = total_weight if total_weight > 0 else 100.0
            cov_pct = round((covered_weight / denom) * 100.0, 1)
            models_used_report = f"成分股加權 ({matched_count}/{len(holdings)}檔, 覆蓋{cov_pct}%)"
            confidence = "高" if cov_pct >= 70 else ("中" if cov_pct >= 40 else "低")
        else:
            etf_fair_value = round(etf_price, 2)
            etf_upside = 0.0
            models_used_report = "成分股加權（尚無成分股資料，以現價為基準）"
            confidence = "低"

        combo_signal = build_combo_signal(etf_upside, tech.get("tech_score", 0), tech.get("rsi14"))

        etf_items.append({
            "symbol": cfg["symbol"],
            "raw_ticker": etf_ticker,
            "name": cfg["name"],
            "sector": cfg["sector"],
            "is_etf": True,
            "current_price": round(etf_price, 2),
            "fair_value": etf_fair_value,
            "upside_percent": etf_upside,
            "confidence": confidence,
            "models": {},
            "models_used": models_used_report,
            "combo_signal": combo_signal,
            **tech,
        })

    return etf_items + results


def save_output(data):
    output_paths = ["valuation_data.json"]
    if os.path.isdir("docs"):
        output_paths.append(os.path.join("docs", "valuation_data.json"))

    for path in output_paths:
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"[INFO] Wrote {len(data)} items to {path}")


if __name__ == "__main__":
    market_data = fetch_all_market_data()
    save_output(market_data)