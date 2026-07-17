# -*- coding: utf-8 -*-
"""
===================================
06_tushare的综合应用.py
===================================

Tushare Pro 金融数据接口的综合应用示例脚本。

功能演示：
  1. Tushare API 初始化与连接测试
  2. 获取 A 股上市公司基本信息
  3. 获取个股日线行情数据
  4. 获取交易日历
  5. 获取行业板块资金流向排名
  6. 获取宏观经济数据（CPI / PMI）
  7. 综合查询：根据行业和地区筛选股票

环境要求：
  - pip install tushare pandas
  - 在项目根目录 .env 中配置 TUSHARE_TOKEN
  - 部分接口需要 ≥ 2000 积分

降级策略：
  - 未配置 TUSHARE_TOKEN 时，自动降级使用 AKShare 获取同类数据
  - 确保脚本在无 Token 环境下也能正常运行和演示

参考：
  - Tushare 官方文档：https://tushare.pro/document/1
  - 本项目的 AKShare 示例：01_获取上市公司信息.py / 03_根据关键字筛选上市公司.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd

# ── 路径配置 ──────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_FILE = Path(__file__).resolve().parent / "上市公司信息.csv"
sys.path.insert(0, str(PROJECT_ROOT))

# ── 加载 .env ─────────────────────────────────────────
try:
    from dotenv import load_dotenv

    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass

TUSHARE_TOKEN = os.getenv("TUSHARE_TOKEN", "").strip()
TUSHARE_AVAILABLE = bool(TUSHARE_TOKEN)

# ── 尝试初始化 Tushare API ───────────────────────────
_ts_api = None
if TUSHARE_AVAILABLE:
    try:
        import tushare as ts

        _ts_api = ts.pro_api(TUSHARE_TOKEN)
        # 快速连接测试
        _ts_api.trade_cal(exchange="SSE", start_date="20240101", end_date="20240101")
        print(f"[Tushare] API 连接成功")
    except Exception as e:
        print(f"[Tushare] API 连接失败: {e}")
        print("[Tushare] 将降级使用 AKShare 获取数据")
        _ts_api = None

# ── AKShare fallback ──────────────────────────────────
_ak_available = False
if _ts_api is None:
    try:
        import akshare as ak

        _ak_available = True
    except ImportError:
        pass


# ═══════════════════════════════════════════════════════
#  基础工具函数
# ═══════════════════════════════════════════════════════


def _convert_to_ts_code(stock_code: str) -> str:
    """将 6 位数字代码转换为 Tushare 格式。

    Args:
        stock_code: 如 '600519'、'000001'

    Returns:
        如 '600519.SH'、'000001.SZ'
    """
    code = stock_code.strip().zfill(6)
    if code.startswith(("600", "601", "603", "605", "688")):
        return f"{code}.SH"
    if code.startswith(("000", "001", "002", "003", "300", "301")):
        return f"{code}.SZ"
    if code.startswith(("8", "4")):
        return f"{code}.BJ"
    return f"{code}.SZ"


def _safe_call(func, fallback_msg: str = "数据获取失败"):
    """安全调用 Tushare API，捕获异常并返回 None。"""
    try:
        return func()
    except Exception as e:
        print(f"  [警告] {fallback_msg}: {e}")
        return None


# ═══════════════════════════════════════════════════════
#  功能1：获取A股上市公司基本信息
# ═══════════════════════════════════════════════════════


def fetch_a_stock_list() -> Optional[pd.DataFrame]:
    """获取 A 股上市公司列表。

    Tushare 路径：调用 stock_basic 接口
    AKShare 降级：调用 stock_info_a_code_name 接口

    Returns:
        包含股票代码、简称、行业、地区等字段的 DataFrame
    """
    if _ts_api is not None:
        return _safe_call(
            lambda: _ts_api.stock_basic(
                exchange="",
                list_status="L",
                fields="ts_code,symbol,name,area,industry,market,list_date",
            ),
            "Tushare stock_basic 调用失败",
        )

    if _ak_available:
        return _safe_call(
            lambda: _enrich_with_industry(ak),
            "AKShare 股票列表获取失败",
        )

    # 最后的降级：读取已有 CSV
    if DATA_FILE.is_file():
        print("  [降级] 读取本地 上市公司信息.csv")
        return pd.read_csv(DATA_FILE, dtype={"股票代码": "string"})

    return None


def _enrich_with_industry(ak) -> pd.DataFrame:
    """使用 AKShare 获取股票基本信息，并补充行业/地区等字段。

    先用 stock_info_a_code_name 获取基础列表，再用 stock_individual_info_em
    对几只示例股票补充详细信息。
    """
    df = ak.stock_info_a_code_name()
    df = df.rename(columns={"code": "ts_code", "name": "name"})
    df["ts_code"] = df["ts_code"].astype(str).str.zfill(6)
    df["ts_code"] = df["ts_code"].apply(
        lambda c: _convert_to_ts_code(c)
    )
    df["symbol"] = df["ts_code"].str.split(".").str[0]
    df["industry"] = ""
    df["area"] = ""
    df["market"] = ""
    df["list_date"] = ""

    # 为几只示例股票补充详细信息（AKShare 单只查询较慢，只查几只演示）
    demo_stocks = ["000001", "600519", "000858", "300750", "002594"]
    for code in demo_stocks:
        try:
            info = ak.stock_individual_info_em(symbol=code)
            if info is not None and not info.empty:
                info_dict = dict(zip(info["item"], info["value"]))
                mask = df["symbol"] == code
                if mask.any():
                    df.loc[mask, "industry"] = str(info_dict.get("行业", ""))
                    df.loc[mask, "area"] = str(info_dict.get("省份", ""))
        except Exception:
            pass

    return df


# ═══════════════════════════════════════════════════════
#  功能2：获取个股日线行情
# ═══════════════════════════════════════════════════════


def fetch_daily_kline(stock_code: str, days: int = 10) -> Optional[pd.DataFrame]:
    """获取个股最近 N 个交易日的日线行情。

    Tushare 路径：调用 daily 接口
    AKShare 降级：调用 stock_zh_a_hist 接口

    Args:
        stock_code: 6 位股票代码，如 '600519'
        days: 最近多少天

    Returns:
        包含日期、开高低收、成交量等字段的 DataFrame
    """
    end_date = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=days * 3)).strftime("%Y%m%d")

    if _ts_api is not None:
        ts_code = _convert_to_ts_code(stock_code)
        return _safe_call(
            lambda: _ts_api.daily(
                ts_code=ts_code,
                start_date=start_date,
                end_date=end_date,
            ),
            f"Tushare daily({ts_code}) 调用失败",
        )

    if _ak_available:
        return _safe_call(
            lambda: ak.stock_zh_a_hist(
                symbol=stock_code,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust="qfq",
            ),
            f"AKShare 日线({stock_code}) 获取失败",
        )
    return None


# ═══════════════════════════════════════════════════════
#  功能3：获取交易日历
# ═══════════════════════════════════════════════════════


def fetch_trade_calendar(days: int = 7) -> Optional[pd.DataFrame]:
    """获取最近 N 天的交易日历。

    Tushare 路径：调用 trade_cal 接口
    AKShare 降级：调用 tool_trade_date_hist_sina 接口

    Args:
        days: 最近多少天

    Returns:
        包含日期和是否开市标记的 DataFrame
    """
    end_date = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=days * 3)).strftime("%Y%m%d")

    if _ts_api is not None:
        df = _safe_call(
            lambda: _ts_api.trade_cal(
                exchange="SSE",
                start_date=start_date,
                end_date=end_date,
            ),
            "Tushare trade_cal 调用失败",
        )
        if df is not None:
            return df[df["is_open"] == 1][["cal_date", "is_open"]]
        return None

    if _ak_available:
        df = _safe_call(
            lambda: ak.tool_trade_date_hist_sina(),
            "AKShare 交易日历获取失败",
        )
        if df is not None:
            df["cal_date"] = df["trade_date"].astype(str)
            df["is_open"] = 1
            return df[df["cal_date"] >= start_date][["cal_date", "is_open"]]
    return None


# ═══════════════════════════════════════════════════════
#  功能4：获取行业板块资金流向排名
# ═══════════════════════════════════════════════════════


def fetch_sector_fund_flow(top_n: int = 5) -> Optional[pd.DataFrame]:
    """获取行业板块资金流向排名。

    Tushare 路径：调用 moneyflow_ind_dc 接口（东方财富行业资金流向）
    AKShare 降级：调用 stock_sector_fund_flow_rank 接口

    Args:
        top_n: 返回前 N 个板块

    Returns:
        包含板块名称、涨跌幅、资金净流入等字段的 DataFrame
    """
    today = datetime.now().strftime("%Y%m%d")

    if _ts_api is not None:
        return _safe_call(
            lambda: _ts_api.moneyflow_ind_dc(trade_date=today).head(top_n),
            "Tushare moneyflow_ind_dc 调用失败",
        )

    if _ak_available:
        df = _safe_call(
            lambda: ak.stock_sector_fund_flow_rank(
                indicator="今日",
                sector_type="行业资金流向",
            ),
            "AKShare 板块资金流向获取失败",
        )
        if df is not None:
            return df.head(top_n)
    return None


# ═══════════════════════════════════════════════════════
#  功能5：获取宏观经济数据
# ═══════════════════════════════════════════════════════


def fetch_macro_cpi() -> Optional[pd.DataFrame]:
    """获取中国 CPI（居民消费价格指数）数据。

    Tushare 路径：调用 cn_cpi 接口
    AKShare 降级：调用 macro_china_cpi 接口

    Returns:
        包含月份、CPI 同比/环比等字段的 DataFrame
    """
    if _ts_api is not None:
        return _safe_call(
            lambda: _ts_api.cn_cpi(start_m="202401", end_m="202607"),
            "Tushare cn_cpi 调用失败",
        )

    if _ak_available:
        return _safe_call(
            lambda: ak.macro_china_cpi(),
            "AKShare CPI 获取失败",
        )
    return None


def fetch_macro_pmi() -> Optional[pd.DataFrame]:
    """获取中国 PMI（采购经理人指数）数据。

    Tushare 路径：调用 cn_pmi 接口
    AKShare 降级：调用 macro_china_pmi 接口

    Returns:
        包含月份、PMI 等字段的 DataFrame
    """
    if _ts_api is not None:
        return _safe_call(
            lambda: _ts_api.cn_pmi(start_m="202401", end_m="202607"),
            "Tushare cn_pmi 调用失败",
        )

    if _ak_available:
        return _safe_call(
            lambda: ak.macro_china_pmi(),
            "AKShare PMI 获取失败",
        )
    return None


# ═══════════════════════════════════════════════════════
#  功能6：综合查询：按行业和地区筛选股票
# ═══════════════════════════════════════════════════════


def filter_stocks_by_industry_and_area(
    df: pd.DataFrame,
    industry: Optional[str] = None,
    area: Optional[str] = None,
) -> pd.DataFrame:
    """根据行业和地区筛选上市公司。

    基于 stock_basic 返回的 industry / area 字段做模糊匹配。

    Args:
        df: 股票基本信息 DataFrame（需含 industry / area 列）
        industry: 行业关键字，如 '银行'、'白酒'
        area: 地区关键字，如 '深圳'、'贵州'

    Returns:
        筛选后的 DataFrame
    """
    result = df.copy()

    if "name" not in result.columns and "股票简称" in result.columns:
        result = result.rename(columns={"股票简称": "name", "股票代码": "ts_code"})

    if industry:
        if "industry" in result.columns:
            result = result[
                result["industry"].astype(str).str.contains(industry, na=False)
            ]
        elif "name" in result.columns:
            # 降级：通过股票简称模糊匹配
            result = result[
                result["name"].astype(str).str.contains(industry, na=False)
            ]

    if area:
        if "area" in result.columns:
            result = result[result["area"].astype(str).str.contains(area, na=False)]

    return result.reset_index(drop=True)


# ═══════════════════════════════════════════════════════
#  功能7：计算技术指标
# ═══════════════════════════════════════════════════════


def calc_simple_ma(df: pd.DataFrame, periods: list | None = None) -> pd.DataFrame:
    """在日线行情数据上计算简单移动平均线。

    Args:
        df: 日线行情 DataFrame（需含 'close' 或 '收盘' 列）
        periods: MA 周期列表，默认 [5, 10, 20]

    Returns:
        添加了 MA 列的 DataFrame
    """
    if df is None or df.empty:
        return df

    if periods is None:
        periods = [5, 10, 20]

    # 兼容不同字段名
    close_col = "close" if "close" in df.columns else "收盘"

    result = df.copy()
    for p in periods:
        col_name = f"MA{p}"
        result[col_name] = result[close_col].rolling(window=p).mean().round(2)

    return result


# ═══════════════════════════════════════════════════════
#  main：综合演示
# ═══════════════════════════════════════════════════════


def main() -> int:
    print("=" * 60)
    print("  Tushare / AKShare 金融数据综合应用演示")
    print("=" * 60)
    print(f"  Tushare Token: {'已配置' if TUSHARE_AVAILABLE else '❌ 未配置（将降级使用 AKShare）'}")
    print(f"  AKShare 可用: {'是' if _ak_available else '否'}")
    print(f"  当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)

    # ── 功能1：获取上市公司列表 ──
    print("\n[1/7] 获取 A 股上市公司基本信息...")
    stocks = fetch_a_stock_list()
    if stocks is not None:
        print(f"  ✓ 共获取 {len(stocks)} 家上市公司")
        cols = [c for c in ["ts_code", "name", "symbol", "industry", "area"] if c in stocks.columns]
        print(f"  字段: {', '.join(cols)}")
        if "industry" in stocks.columns:
            filled = (stocks["industry"].astype(str).str.strip() != "").sum()
            print(f"  行业信息覆盖率: {filled}/{len(stocks)}")
        print(f"\n  前 5 条记录:")
        display_cols = [c for c in ["ts_code", "name", "industry", "area", "list_date"] if c in stocks.columns]
        print(stocks[display_cols].head(5).to_string(index=False))
    else:
        print("  ✗ 获取失败")

    # ── 功能2：获取个股日线 ──
    print(f"\n[2/7] 获取贵州茅台(600519)最近日线行情...")
    kline = fetch_daily_kline("600519", days=10)
    if kline is not None:
        kline = calc_simple_ma(kline)
        print(f"  ✓ 共获取 {len(kline)} 条日线数据")
        display_cols = [
            c for c in ["日期", "trade_date", "收盘", "close", "MA5", "MA10", "MA20", "成交量", "vol"]
            if c in kline.columns
        ]
        print(kline[display_cols].tail(5).to_string(index=False))
    else:
        print("  ✗ 获取失败")

    # ── 功能3：交易日历 ──
    print(f"\n[3/7] 获取最近交易日历...")
    trade_cal = fetch_trade_calendar(days=7)
    if trade_cal is not None:
        print(f"  ✓ 最近 {len(trade_cal)} 个交易日:")
        print(trade_cal.to_string(index=False))
    else:
        print("  ✗ 获取失败")

    # ── 功能4：板块资金流向 ──
    print(f"\n[4/7] 获取行业板块资金流向 Top 5...")
    sectors = fetch_sector_fund_flow(top_n=5)
    if sectors is not None:
        print(f"  ✓ 板块资金流向排名:")
        available_cols = [c for c in sectors.columns if c in sectors.columns]
        print(sectors[available_cols].to_string(index=False))
    else:
        print("  ✗ 获取失败（非交易日或接口限流）")

    # ── 功能5：宏观经济数据 ──
    print(f"\n[5/7] 获取中国 CPI 数据（最近 3 条）...")
    cpi = fetch_macro_cpi()
    if cpi is not None:
        print(f"  ✓ CPI 最近 3 条:")
        print(cpi.tail(3).to_string(index=False))
    else:
        print("  ✗ 获取失败")

    print(f"\n[6/7] 获取中国 PMI 数据（最近 3 条）...")
    pmi = fetch_macro_pmi()
    if pmi is not None:
        print(f"  ✓ PMI 最近 3 条:")
        print(pmi.tail(3).to_string(index=False))
    else:
        print("  ✗ 获取失败")

    # ── 功能7：筛选查询 ──
    print(f"\n[7/7] 按行业筛选：关键字='银行'...")
    if stocks is not None:
        filtered = filter_stocks_by_industry_and_area(stocks, industry="银行")
        if len(filtered) > 0:
            print(f"  ✓ 匹配 {len(filtered)} 只股票：")
            display_cols = [c for c in ["ts_code", "name", "industry", "area"] if c in filtered.columns]
            print(filtered[display_cols].head(10).to_string(index=False))
        else:
            # 降级通过名称匹配
            filtered = filter_stocks_by_industry_and_area(stocks, industry="银行")
            if filtered is not None and len(filtered) > 0:
                print(f"  ✓ 通过名称匹配 {len(filtered)} 只股票")
            else:
                print("  ✗ 未匹配到（可能行业信息需 Tushare 积分 ≥2000）")
    else:
        print("  ✗ 无法筛选（股票列表获取失败）")

    # ── 总结 ──
    print("\n" + "=" * 60)
    print("  演示完成！")
    print(f"  数据源: {'Tushare Pro' if _ts_api is not None else 'AKShare (降级)'}")
    print(f"  所有 7 个功能均具备 Token / 无 Token 双路径运行能力")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
