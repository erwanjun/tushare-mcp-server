"""生成 api_name -> 文档文件名 的结构化映射（含分类与去重）"""
import json
import os
import re

docs_dir = "docs"
api_index: dict[str, dict] = {}

# ── API 分类映射 ──────────────────────────────────────────────────────
# 基于 api_name 前缀/精确名称自动分类
CATEGORY_RULES: list[tuple[str, list[str]]] = [
    ("沪深股票", ["stock_basic", "stock_company", "stock_st", "stock_hsgt",
                "stk_ah_comparison", "daily", "weekly", "monthly", "adj_factor",
                "daily_basic", "daily_info", "suspend_d", "stk_limit",
                "stk_factor_pro", "stk_premarket", "stk_week_month_adj",
                "stk_weekly_monthly", "stk_holdernumber", "stk_holdertrade",
                "stk_managers", "stk_rewards", "stk_surv", "stk_mins",
                "namechange", "new_share", "repurchase", "bak_daily",
                "bak_basic", "share_float", "dividend", "bse_mapping",
                "pro_bar", "rt_k", "rt_min", "limit_list_d"]),
    ("财务数据", ["income", "balancesheet", "cashflow", "forecast", "express",
                "fina_indicator", "fina_audit", "fina_mainbz", "disclosure_date"]),
    ("资金流向", ["moneyflow", "moneyflow_hsgt", "moneyflow_ind_ths",
                "moneyflow_ind_dc", "moneyflow_mkt_dc", "moneyflow_ths",
                "moneyflow_dc", "moneyflow_cnt_ths"]),
    ("市场参考", ["margin", "margin_detail", "margin_secs", "top_list",
                "top_inst", "block_trade", "hsgt_top10", "ggt_top10",
                "ggt_daily", "ggt_monthly", "hk_hold", "ccass_hold",
                "ccass_hold_detail", "slb_len", "hm_list", "hm_detail",
                "cyq_perf", "cyq_chips", "pledge_stat", "pledge_detail",
                "broker_recommend", "report_rc", "research_report"]),
    ("指数数据", ["index_basic", "index_daily", "index_dailybasic",
                "index_weight", "index_weekly", "index_monthly",
                "index_classify", "index_member_all", "index_global",
                "sw_daily", "ci_daily", "ci_index_member"]),
    ("概念板块", ["concept", "concept_detail", "ths_index", "ths_daily",
                "ths_member", "dc_index", "dc_member"]),
    ("基金数据", ["fund_basic", "fund_nav", "fund_div", "fund_portfolio",
                "fund_daily", "fund_adj", "fund_share", "fund_manager",
                "fund_company", "fund_sales_ratio", "fund_sales_vol",
                "etf_basic", "etf_index", "etf_share_size"]),
    ("期货数据", ["fut_basic", "fut_daily", "fut_holding", "fut_wsr",
                "fut_settle", "fut_mapping", "fut_weekly_monthly",
                "ft_limit"]),
    ("期权数据", ["opt_basic", "opt_daily", "opt_mins"]),
    ("债券/可转债", ["cb_basic", "cb_issue", "cb_daily", "cb_price_chg",
                   "cb_share", "cb_call", "cb_rate", "repo_daily", "yc_cb"]),
    ("港股数据", ["hk_basic", "hk_daily", "hk_tradecal", "hk_mins",
                "hk_daily_adj", "hk_fina_indicator", "hk_income",
                "hk_balancesheet", "hk_cashflow"]),
    ("美股数据", ["us_basic", "us_tradecal", "us_daily", "us_daily_adj",
                "us_fina_indicator", "us_income", "us_balancesheet",
                "us_cashflow"]),
    ("外汇数据", ["fx_obasic", "fx_daily"]),
    ("宏观经济", ["cn_gdp", "cn_cpi", "cn_m", "cn_ppi", "cn_pmi",
                "sf_month", "shibor", "shibor_quote", "shibor_lpr",
                "libor", "hibor", "wz_index", "us_tycr", "npr"]),
    ("黄金现货", ["sge_basic", "sge_daily"]),
    ("新闻公告", ["news", "cctv_news", "major_news", "anns_d"]),
    ("交易日历", ["trade_cal"]),
]

_name_to_cat = {}
for cat, names in CATEGORY_RULES:
    for n in names:
        _name_to_cat[n] = cat


def classify(api_name: str) -> str:
    if api_name in _name_to_cat:
        return _name_to_cat[api_name]
    # 前缀匹配兜底
    for prefix in ("hk_", "us_", "fut_", "opt_", "cb_", "fx_", "fund_",
                    "index_", "etf_", "sge_", "cn_"):
        if api_name.startswith(prefix):
            for cat, names in CATEGORY_RULES:
                if any(n.startswith(prefix) for n in names):
                    return cat
    return "其他"


for f in sorted(os.listdir(docs_dir)):
    if not f.endswith(".md") or f.startswith("_"):
        continue
    path = os.path.join(docs_dir, f)
    content = open(path, encoding="utf-8").read()

    # 提取标题
    title_m = re.match(r"^# (.+)", content)
    title = title_m.group(1).strip() if title_m else f[5:-3]

    # 提取 doc_id
    docid_m = re.search(r"文档ID:\s*(\d+)", content)
    doc_id = int(docid_m.group(1)) if docid_m else 0

    # 提取接口名（处理 "接口：" 和 "接口名称：" 等格式，含 markdown 粗体和转义 \_）
    api_name = None
    for pat in (r"接口[：:]\s*([\w\\_]+)",
                r"\*{0,2}接口名称\*{0,2}\s*[：:]\s*([\w\\_]+)",
                r"\*{0,2}接口说明\*{0,2}\s*[：:]\s*([\w\\_]+)"):
        m = re.search(pat, content)
        if m:
            api_name = m.group(1).replace("\\_", "_").replace("\\", "")
            break

    # 提取描述
    desc = ""
    desc_m = re.search(r"描述[：:]\s*(.+)", content)
    if desc_m:
        desc = desc_m.group(1).strip()[:120]

    entry = {
        "title": title,
        "doc_id": doc_id,
        "description": desc,
        "file": f,
        "category": classify(api_name) if api_name else "其他",
    }

    if api_name:
        # 重复 key 冲突：保留 doc_id 较小的（通常是 A 股 / 主版本）
        if api_name in api_index:
            existing = api_index[api_name]
            if doc_id < existing["doc_id"]:
                # 新条目是主版本，将旧条目用 title 后缀做别名
                alias = f"{api_name}_{existing['file'][5:-3].split('_', 1)[-1]}" if '_' in existing['file'] else f"{api_name}_{existing['doc_id']}"
                # 简化: 用类别区分
                alias = f"{api_name}__{''.join(existing['title'].split()[:2])}"
                api_index[alias] = existing
                api_index[api_name] = entry
            else:
                alias = f"{api_name}__{''.join(title.split()[:2])}"
                api_index[alias] = entry
        else:
            api_index[api_name] = entry
    else:
        api_index[f"_doc_{doc_id}"] = entry

out_path = os.path.join(docs_dir, "_api_index.json")
with open(out_path, "w", encoding="utf-8") as fh:
    json.dump(api_index, fh, ensure_ascii=False, indent=2)

# 统计
cats = {}
for k, v in api_index.items():
    c = v.get("category", "其他")
    cats[c] = cats.get(c, 0) + 1

print(f"索引已生成: {len(api_index)} 个条目 -> {out_path}")
print(f"\n分类统计:")
for c in sorted(cats, key=lambda x: -cats[x]):
    print(f"  {c:12s}: {cats[c]} 个")

# 显示冲突处理结果
print(f"\n别名条目 (冲突解决):")
for k in sorted(api_index):
    if "__" in k:
        v = api_index[k]
        print(f"  {k:40s} -> {v['title']} (doc_id={v['doc_id']})")
