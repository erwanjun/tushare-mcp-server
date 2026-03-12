# tushare-mcp-server

[English](README.md) | 中文

[Tushare Pro](https://tushare.pro) 金融数据 MCP 服务器。通过 [Model Context Protocol (MCP)](https://modelcontextprotocol.io) 为 AI 助手（GitHub Copilot、Claude 等）提供 A 股、指数、基金、期货、期权、债券、外汇、港股、美股、宏观经济等全方位金融数据查询能力。

## 功能

- **通用查询** `tushare_query` — 可调用任意 Tushare Pro 的 173 个 API 接口
- **15 个便捷工具** — 股票列表、日线行情、每日指标、利润表、资产负债表、现金流量表、财务指标、指数日线、资金流向、概念/板块、基金列表/净值、Shibor 利率
- **内置文档查询** `get_api_doc` / `search_api_docs` — 按接口名或关键词查询 API 参数说明
- **分类索引** — 173 个接口按 18 个类别整理

### 数据覆盖

| 类别 | 数量 | 包含接口 |
|------|------|----------|
| 沪深股票 | 37 | stock_basic, daily, weekly, monthly, daily_basic, adj_factor, pro_bar 等 |
| 财务数据 | 9 | income, balancesheet, cashflow, fina_indicator, forecast 等 |
| 市场参考 | 23 | margin, top_list, block_trade, hsgt_top10, pledge_stat 等 |
| 指数数据 | 13 | index_basic, index_daily, index_weight, sw_daily, ci_daily 等 |
| 资金流向 | 8 | moneyflow, moneyflow_hsgt, moneyflow_ind_ths 等 |
| 基金数据 | 14 | fund_basic, fund_nav, fund_daily, etf_basic, fund_portfolio 等 |
| 期货数据 | 8 | fut_basic, fut_daily, fut_holding, fut_mapping 等 |
| 期权数据 | 3 | opt_basic, opt_daily, opt_mins |
| 债券/可转债 | 9 | cb_basic, cb_daily, cb_issue, repo_daily, yc_cb 等 |
| 港股数据 | 9 | hk_basic, hk_daily, hk_income, hk_balancesheet 等 |
| 美股数据 | 8 | us_basic, us_daily, us_income, us_balancesheet 等 |
| 宏观经济 | 14 | shibor, cn_gdp, cn_cpi, cn_ppi, cn_pmi, libor 等 |
| 概念板块 | 5 | ths_index, ths_daily, dc_index, dc_member, ths_member |
| 其他 | 13 | fx_daily, sge_daily, news, trade_cal 等 |

## 前置条件

- Python 3.10+
- [Tushare Pro](https://tushare.pro/register?invited_code=ANNJLJ) 账号及 API Token

## 快速开始

### 通过 npx 安装（推荐）

无需手动安装，在 MCP 客户端配置即可：

```json
{
  "servers": {
    "tushare": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "tushare-mcp-server"],
      "env": { "TUSHARE_TOKEN": "你的token" }
    }
  }
}
```

### 从源码安装

```bash
git clone https://github.com/erwanjun/tushare-mcp-server.git
cd tushare-mcp-server
python3 -m venv .venv
source .venv/bin/activate
pip install mcp httpx
```

## 配置 Token

三种方式（任选一种）：

1. **`.env` 文件**（推荐）：在项目根目录创建 `.env`
   ```
   TUSHARE_TOKEN=你的token
   ```
2. **环境变量**：`export TUSHARE_TOKEN=你的token`
3. **MCP 客户端配置**：通过 `env` 字段传入（见下方示例）

### VS Code (GitHub Copilot)

`.vscode/mcp.json`：

```json
{
  "servers": {
    "tushare": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "tushare-mcp-server"],
      "env": { "TUSHARE_TOKEN": "你的token" }
    }
  }
}
```

### Claude Desktop

`claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "tushare": {
      "command": "npx",
      "args": ["-y", "tushare-mcp-server"],
      "env": { "TUSHARE_TOKEN": "你的token" }
    }
  }
}
```

## 工具列表

| 工具 | 说明 |
|------|------|
| `tushare_query` | 通用查询 — 可调用任意 Tushare Pro 接口 |
| `get_stock_list` | A 股股票列表 |
| `get_trade_calendar` | 交易日历 |
| `get_daily_bars` | A 股日线行情（未复权） |
| `get_daily_basic` | 每日指标：PE/PB/总市值/流通市值/换手率 |
| `get_income` | 利润表 |
| `get_balancesheet` | 资产负债表 |
| `get_cashflow` | 现金流量表 |
| `get_fina_indicator` | 财务指标（ROE/ROA/毛利率/净利率） |
| `get_index_daily` | 指数日线行情 |
| `get_moneyflow` | 个股资金流向 |
| `get_concept` | 概念股分类 |
| `get_concept_detail` | 概念股成分 |
| `get_fund_basic` | 基金列表 |
| `get_fund_nav` | 基金净值 |
| `get_shibor` | Shibor 拆借利率 |
| `get_api_doc` | 按接口名获取完整 API 文档 |
| `search_api_docs` | 按关键词搜索 API 文档 |

## 维护

```bash
# 重新爬取 Tushare 文档（如接口更新时）
python crawl_docs.py

# 重建 API 索引（爬取后需执行）
python build_index.py
```

## License

MIT
