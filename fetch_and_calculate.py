import json
import math
import os
import time
import yfinance as yf

TW_NAME_MAP = {
    "2330.TW": "台積電", "2317.TW": "鴻海", "2454.TW": "聯發科", "2308.TW": "台達電",
    "2881.TW": "富邦金", "2882.TW": "國泰金", "2412.TW": "中華電", "2891.TW": "中信金",
    "3711.TW": "日月光投控", "2002.TW": "中鋼", "2886.TW": "兆豐金", "5880.TW": "合庫金",
    "1216.TW": "統一", "2912.TW": "統一超", "2884.TW": "玉山金", "5871.TW": "中租-KY",
    "3034.TW": "聯詠", "2357.TW": "華碩", "2382.TW": "廣達", "3231.TW": "緯創",
    "2211.TW": "長榮鋼", "1101.TW": "台泥", "1227.TW": "佳格", "1402.TW": "遠東新",
    "2603.TW": "長榮", "2609.TW": "陽明", "2615.TW": "萬海", "2880.TW": "華南金",
    "2883.TW": "凱基金", "2885.TW": "元大金", "2887.TW": "台新新光金", "2892.TW": "第一金",
    "3045.TW": "台灣大", "4904.TW": "遠傳", "5876.TW": "上海商銀", "6505.TW": "台塑化",
    "9910.TW": "豐泰", "2345.TW": "智邦", "3008.TW": "大立光", "6669.TW": "緯穎",
    "2379.TW": "瑞昱", "3661.TW": "世芯-KY", "3037.TW": "欣興", "2303.TW": "聯電",
    "1301.TW": "台塑", "1303.TW": "南亞", "1590.TW": "亞德客-KY", "2395.TW": "研華",
    "6415.TW": "矽力*-KY", "4938.TW": "和碩",
    "0050.TW": "元大台灣50", "009800.TW": "中信關鍵半導體", "00830.TW": "國泰費城半導體",
}

US_NAME_MAP = {
    "AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "NVIDIA", "GOOGL": "Alphabet",
    "AMZN": "Amazon", "META": "Meta Platforms", "TSLA": "Tesla", "AVGO": "Broadcom",
    "BRK-B": "Berkshire Hathaway", "LLY": "Eli Lilly", "JPM": "JPMorgan Chase",
    "V": "Visa", "XOM": "Exxon Mobil", "UNH": "UnitedHealth", "MA": "Mastercard",
    "COST": "Costco", "PG": "Procter & Gamble", "HD": "Home Depot", "JNJ": "Johnson & Johnson",
    "NFLX": "Netflix", "BAC": "Bank of America", "ABBV": "AbbVie", "KO": "Coca-Cola",
    "CRM": "Salesforce", "CVX": "Chevron", "MRK": "Merck", "AMD": "AMD",
    "PEP": "PepsiCo", "TMO": "Thermo Fisher", "ACN": "Accenture", "ADBE": "Adobe",
    "LIN": "Linde", "MCD": "McDonald's", "CSCO": "Cisco", "WMT": "Walmart",
    "ABT": "Abbott", "PM": "Philip Morris", "DHR": "Danaher", "TXN": "Texas Instruments",
    "INTU": "Intuit", "VZ": "Verizon", "CMCSA": "Comcast", "NOW": "ServiceNow",
    "AMGN": "Amgen", "IBM": "IBM", "GE": "GE Aerospace", "CAT": "Caterpillar",
    "SPGI": "S&P Global", "DIS": "Disney", "HON": "Honeywell",
    "SPY": "SPDR S&P 500 ETF", "SPYM": "SPDR Portfolio S&P 500 ETF",
    "QQQM": "Invesco NASDAQ 100 ETF", "SOXX": "iShares Semiconductor ETF",
    "009815.TWO": "大華美國MAG7+",
}

ETF_TICKERS = ["0050.TW", "009800.TW", "00830.TW", "009815.TWO", "SPY", "SPYM", "QQQM", "SOXX"]

ETF_HOLDINGS_CONFIG = {
    "0050.TW": {
        "2330.TW": 0.56, "2317.TW": 0.05, "2454.TW": 0.04, "2308.TW": 0.03, "2881.TW": 0.025,
    },
    "009800.TW": {
        "2330.TW": 0.28, "2454.TW": 0.14, "2303.TW": 0.08, "3711.TW": 0.07, "2308.TW": 0.06,
    },
    "00830.TW": {
        "NVDA": 0.12, "AVGO": 0.10, "AMD": 0.08, "ASML": 0.07, "TSM": 0.06,
        "TXN": 0.05, "INTC": 0.04, "MU": 0.04, "QCOM": 0.04, "AMAT": 0.04,
    },
    "009815.TWO": {
        "AAPL": 0.14, "MSFT": 0.14, "NVDA": 0.14, "AMZN": 0.14, "META": 0.14,
        "GOOGL": 0.14, "TSLA": 0.14, "TSM": 0.02,
    },
    "SPY": {
        "AAPL": 0.07, "MSFT": 0.07, "NVDA": 0.065, "AMZN": 0.04, "META": 0.025,
        "GOOGL": 0.022, "BRK-B": 0.018, "TSLA": 0.018, "AVGO": 0.016, "JPM": 0.013,
    },
    "SPYM": {
        "AAPL": 0.07, "MSFT": 0.07, "NVDA": 0.065, "AMZN": 0.04, "META": 0.025,
        "GOOGL": 0.022, "BRK-B": 0.018, "TSLA": 0.018, "AVGO": 0.016, "JPM": 0.013,
    },
    "QQQM": {
        "AAPL": 0.09, "MSFT": 0.085, "NVDA": 0.08, "AMZN": 0.055, "META": 0.045,
        "AVGO": 0.04, "GOOGL": 0.035, "TSLA": 0.035, "COST": 0.025, "NFLX": 0.025,
    },
    "SOXX": {
        "NVDA": 0.09, "AVGO": 0.085, "AMD": 0.075, "MU": 0.06, "MRVL": 0.055,
        "INTC": 0.045, "QCOM": 0.045, "TXN": 0.045, "AMAT": 0.045, "LRCX": 0.045,
    },
}

ETF_COMP_TICKERS = sorted({
    comp
    for holdings in ETF_HOLDINGS_CONFIG.values()
    for comp in holdings.keys()
    if not comp.endswith(".TW")
})

TW_STOCKS = [k for k in TW_NAME_MAP.keys() if not k.startswith("00")]
US_STOCKS = [k for k in US_NAME_MAP.keys() if not k.startswith("00") and k not in ETF_TICKERS]
TICKERS = sorted(set(TW_STOCKS + US_STOCKS + ETF_TICKERS + ETF_COMP_TICKERS))

OUTPUT_FILE = "valuation_data.json"


def _safe_float(val):
    if val is None:
        return None
    try:
        f = float(val)
        if math.isnan(f) or math.isinf(f):
            return None
        return f
    except (TypeError, ValueError):
        return None


def _clamp_ratio(val, current_price, low_mult=0.45, high_mult=2.2):
    val = _safe_float(val)
    current_price = _safe_float(current_price)
    if val is None or current_price is None or current_price <= 0 or val <= 0:
        return None, False
    is_outlier = (val < current_price * low_mult) or (val > current_price * high_mult)
    clamped = max(current_price * low_mult, min(current_price * high_mult, val))
    return clamped, is_outlier


def _fetch_ticker_with_retry(ticker_symbol, max_retries=3, base_delay=1.5):
    last_err = None
    for attempt in range(max_retries):
        try:
            t = yf.Ticker(ticker_symbol)
            info = t.info or {}
            hist = t.history(period="2y", auto_adjust=False)
            if hist is not None and not hist.empty:
                return info, hist
            last_err = RuntimeError("Empty history")
        except Exception as e:
            last_err = e
        if attempt < max_retries - 1:
            sleep_sec = base_delay * (2 ** attempt)
            time.sleep(sleep_sec)
    raise last_err if last_err else RuntimeError("Failed to fetch ticker")


def compute_valuation_models(info, current_price):
    models = {}
    outliers = []

    trailing_eps = _safe_float(info.get("trailingEps"))
    forward_eps = _safe_float(info.get("forwardEps"))
    bvps = _safe_float(info.get("bookValue"))
    target_mean = _safe_float(info.get("targetMeanPrice"))
    trailing_pe = _safe_float(info.get("trailingPE"))
    forward_pe = _safe_float(info.get("forwardPE"))
    pb_ratio = _safe_float(info.get("priceToBook"))

    # 1. PE 估值
    pe_candidates = []
    if trailing_eps and trailing_eps > 0:
        fair_pe = trailing_pe if (trailing_pe and 5 <= trailing_pe <= 60) else 18.0
        pe_candidates.append(trailing_eps * fair_pe)
    if forward_eps and forward_eps > 0:
        fair_fpe = forward_pe if (forward_pe and 5 <= forward_pe <= 50) else 16.0
        pe_candidates.append(forward_eps * fair_fpe)
    if pe_candidates:
        raw_pe = sum(pe_candidates) / len(pe_candidates)
        val, is_out = _clamp_ratio(raw_pe, current_price)
        if val is not None:
            models["PE"] = round(val, 2)
            if is_out:
                outliers.append("PE")

    # 2. PB 估值
    if bvps and bvps > 0:
        fair_pb = pb_ratio if (pb_ratio and 0.5 <= pb_ratio <= 12) else 2.2
        raw_pb = bvps * fair_pb
        val, is_out = _clamp_ratio(raw_pb, current_price)
        if val is not None:
            models["PB"] = round(val, 2)
            if is_out:
                outliers.append("PB")

    # 3. 分析師目標價
    if target_mean and target_mean > 0:
        val, is_out = _clamp_ratio(target_mean, current_price, low_mult=0.5, high_mult=2.0)
        if val is not None:
            models["Analyst"] = round(val, 2)
            if is_out:
                outliers.append("Analyst")

    # 4. 簡化 DCF / 盈餘折現
    eps_base = forward_eps if (forward_eps and forward_eps > 0) else trailing_eps
    if eps_base and eps_base > 0:
        growth = _safe_float(info.get("earningsGrowth"))
        g = max(-0.05, min(0.18, growth if growth is not None else 0.06))
        r = 0.095
        dcf_sum = 0.0
        for yr in range(1, 6):
            dcf_sum += (eps_base * ((1 + g) ** yr)) / ((1 + r) ** yr)
        terminal = (eps_base * ((1 + g) ** 5) * 12.0) / ((1 + r) ** 5)
        val, is_out = _clamp_ratio(dcf_sum + terminal, current_price)
        if val is not None:
            models["DCF"] = round(val, 2)
            if is_out:
                outliers.append("DCF")

    if models:
        fair_value = round(sum(models.values()) / len(models), 2)
        model_count = len(models)
        if model_count >= 3 and len(outliers) == 0:
            confidence = "高"
        elif model_count >= 2:
            confidence = "中"
        else:
            confidence = "低"
        models_used = list(models.keys())
    else:
        fair_value = round(current_price, 2)
        confidence = "低"
        models_used = ["現價基準"]

    upside_percent = round(((fair_value - current_price) / current_price) * 100, 2) if current_price > 0 else 0.0

    return {
        "fair_value": fair_value,
        "upside_percent": upside_percent,
        "confidence": confidence,
        "models_used": models_used,
        "outlier_models": outliers,
        "model_breakdown": models,
    }


def compute_technical_indicators(hist_df):
    closes = hist_df["Close"].astype(float)
    highs = hist_df["High"].astype(float)
    lows = hist_df["Low"].astype(float)
    volumes = hist_df["Volume"].fillna(0).astype(float)

    ma5_series = closes.rolling(5).mean()
    ma20_series = closes.rolling(20).mean()
    ma60_series = closes.rolling(60).mean()
    ma240_series = closes.rolling(240).mean()

    delta = closes.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, float("nan"))
    rsi_series = (100 - (100 / (1 + rs))).fillna(50.0)

    low_min = lows.rolling(9).min()
    high_max = highs.rolling(9).max()
    denom = (high_max - low_min).replace(0, float("nan"))
    rsv = ((closes - low_min) / denom * 100).fillna(50.0)

    k_vals, d_vals = [], []
    k_prev, d_prev = 50.0, 50.0
    for val in rsv:
        k_curr = (2.0 / 3.0) * k_prev + (1.0 / 3.0) * float(val)
        d_curr = (2.0 / 3.0) * d_prev + (1.0 / 3.0) * k_curr
        k_vals.append(k_curr)
        d_vals.append(d_curr)
        k_prev, d_prev = k_curr, d_curr

    kd_k = round(k_vals[-1], 2) if k_vals else 50.0
    kd_d = round(d_vals[-1], 2) if d_vals else 50.0
    kd_k_prev = k_vals[-2] if len(k_vals) >= 2 else kd_k
    kd_d_prev = d_vals[-2] if len(d_vals) >= 2 else kd_d

    if kd_k_prev <= kd_d_prev and kd_k > kd_d:
        kd_cross = "golden"
    elif kd_k_prev >= kd_d_prev and kd_k < kd_d:
        kd_cross = "death"
    else:
        kd_cross = "none"

    rsi_14 = round(_safe_float(rsi_series.iloc[-1]) or 50.0, 2)
    last_close = _safe_float(closes.iloc[-1]) or 0.0
    ma20 = _safe_float(ma20_series.iloc[-1])
    ma60 = _safe_float(ma60_series.iloc[-1])
    ma240 = _safe_float(ma240_series.iloc[-1])

    if kd_cross == "golden" and kd_k < 65:
        tech_signal = "黃金交叉"
    elif kd_cross == "death" and kd_k > 35:
        tech_signal = "死亡交叉"
    elif ma20 and ma60 and last_close > ma20 > ma60:
        tech_signal = "多頭排列"
    elif ma20 and ma60 and last_close < ma20 < ma60:
        tech_signal = "空頭排列"
    else:
        tech_signal = "盤整"

    history_rows = []
    tail_df = hist_df.tail(250)
    for idx, row in tail_df.iterrows():
        dt_str = idx.strftime("%Y-%m-%d") if hasattr(idx, "strftime") else str(idx)[:10]
        c_val = _safe_float(row.get("Close"))
        if c_val is None:
            continue
        m5 = _safe_float(ma5_series.get(idx))
        m20 = _safe_float(ma20_series.get(idx))
        m60 = _safe_float(ma60_series.get(idx))
        m240 = _safe_float(ma240_series.get(idx))
        history_rows.append({
            "date": dt_str,
            "open": round(_safe_float(row.get("Open")) or c_val, 2),
            "high": round(_safe_float(row.get("High")) or c_val, 2),
            "low": round(_safe_float(row.get("Low")) or c_val, 2),
            "close": round(c_val, 2),
            "volume": int(_safe_float(volumes.get(idx)) or 0),
            "ma5": round(m5, 2) if m5 is not None else None,
            "ma20": round(m20, 2) if m20 is not None else None,
            "ma60": round(m60, 2) if m60 is not None else None,
            "ma240": round(m240, 2) if m240 is not None else None,
        })

    return {
        "rsi_14": rsi_14,
        "kd_k": kd_k,
        "kd_d": kd_d,
        "kd_cross": kd_cross,
        "tech_signal": tech_signal,
        "ma20": round(ma20, 2) if ma20 is not None else None,
        "ma60": round(ma60, 2) if ma60 is not None else None,
        "ma240": round(ma240, 2) if ma240 is not None else None,
        "history": history_rows,
    }


def _build_etf_weighted_valuation(etf_symbol, etf_price, results_map):
    holdings = ETF_HOLDINGS_CONFIG.get(etf_symbol, {})
    if not holdings or etf_price <= 0:
        return None

    total_raw_weight = sum(holdings.values())
    weighted_upside = 0.0
    covered_weight = 0.0
    used_components = []

    for comp_symbol, raw_weight in holdings.items():
        comp_data = results_map.get(comp_symbol)
        if not comp_data:
            continue
        upside = _safe_float(comp_data.get("upside_percent"))
        if upside is None:
            continue
        weighted_upside += raw_weight * upside
        covered_weight += raw_weight
        used_components.append(comp_symbol)

    if covered_weight <= 0:
        return None

    norm_upside = weighted_upside / covered_weight
    fair_value = round(etf_price * (1.0 + norm_upside / 100.0), 2)
    coverage_ratio = round((covered_weight / total_raw_weight) * 100.0, 1) if total_raw_weight > 0 else 0.0

    return {
        "fair_value": fair_value,
        "upside_percent": round(norm_upside, 2),
        "confidence": "高" if coverage_ratio >= 70 else ("中" if coverage_ratio >= 40 else "低"),
        "models_used": [f"成分股加權({len(used_components)}/{len(holdings)}, 覆蓋{coverage_ratio}%)"],
        "coverage_ratio": coverage_ratio,
    }


def fetch_all_market_data():
    results = {}
    failed_tickers = []

    for idx, symbol in enumerate(TICKERS, start=1):
        try:
            info, hist = _fetch_ticker_with_retry(symbol)
            closes = hist["Close"].dropna()
            if closes.empty:
                failed_tickers.append(symbol)
                continue

            current_price = _safe_float(closes.iloc[-1])
            if current_price is None or current_price <= 0:
                failed_tickers.append(symbol)
                continue

            prev_close = _safe_float(closes.iloc[-2]) if len(closes) >= 2 else current_price
            change_percent = round(((current_price - prev_close) / prev_close) * 100.0, 2) if prev_close else 0.0

            is_tw = symbol.endswith(".TW") or symbol.endswith(".TWO")
            market = "TW" if is_tw else "US"
            asset_type = "ETF" if symbol in ETF_TICKERS else "STOCK"
            name = TW_NAME_MAP.get(symbol) or US_NAME_MAP.get(symbol) or info.get("shortName") or symbol

            tech = compute_technical_indicators(hist)
            val = compute_valuation_models(info, current_price)

            results[symbol] = {
                "symbol": symbol,
                "name": name,
                "market": market,
                "asset_type": asset_type,
                "sector": info.get("sector") or ("ETF" if asset_type == "ETF" else "N/A"),
                "currency": info.get("currency") or ("TWD" if is_tw else "USD"),
                "current_price": round(current_price, 2),
                "change_percent": change_percent,
                "fair_value": val["fair_value"],
                "upside_percent": val["upside_percent"],
                "confidence": val["confidence"],
                "models_used": val["models_used"],
                "outlier_models": val["outlier_models"],
                "model_breakdown": val["model_breakdown"],
                "rsi_14": tech["rsi_14"],
                "kd_k": tech["kd_k"],
                "kd_d": tech["kd_d"],
                "kd_cross": tech["kd_cross"],
                "tech_signal": tech["tech_signal"],
                "ma20": tech["ma20"],
                "ma60": tech["ma60"],
                "ma240": tech["ma240"],
                "history": tech["history"],
            }
        except Exception as e:
            print(f"[WARN] Failed {symbol}: {e}")
            failed_tickers.append(symbol)

        if idx % 15 == 0:
            time.sleep(0.8)

    # 更新 ETF 成分股加權估值
    for etf_symbol in ETF_TICKERS:
        if etf_symbol not in results:
            continue
        etf_entry = results[etf_symbol]
        weighted = _build_etf_weighted_valuation(etf_symbol, etf_entry["current_price"], results)
        if weighted:
            etf_entry["fair_value"] = weighted["fair_value"]
            etf_entry["upside_percent"] = weighted["upside_percent"]
            etf_entry["confidence"] = weighted["confidence"]
            etf_entry["models_used"] = weighted["models_used"]
            etf_entry["coverage_ratio"] = weighted["coverage_ratio"]

    return results, failed_tickers


def save_output(results, failed_tickers, filepath=OUTPUT_FILE):
    min_expected = max(5, len(TICKERS) // 4)
    if len(results) < min_expected:
        raise RuntimeError(
            f"Aborting save: only {len(results)}/{len(TICKERS)} tickers succeeded "
            f"(minimum required: {min_expected}). Preserving existing {filepath}."
        )

    payload = {
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_count": len(results),
        "failed_tickers": failed_tickers,
        "items": results,
    }

    tmp_path = f"{filepath}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, filepath)
    print(f"Saved {len(results)} items to {filepath} (failed: {len(failed_tickers)})")


if __name__ == "__main__":
    data, failed = fetch_all_market_data()
    save_output(data, failed, OUTPUT_FILE)
