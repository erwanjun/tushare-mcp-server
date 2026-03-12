"""
批量爬取 Tushare 文档页面
直接获取 HTML 并转换为 Markdown
"""
import asyncio
import os
import re
import sys
import time

import httpx
from bs4 import BeautifulSoup
from markdownify import markdownify as md

# 从侧边栏提取的所有文档页面 doc_id 和标题
DOC_PAGES = [
    # 基础数据
    (25, "股票列表"),
    (329, "每日股本盘前"),
    (26, "交易日历"),
    (397, "ST股票列表"),
    (423, "ST风险警示板股票"),
    (398, "沪深港通股票列表"),
    (100, "股票曾用名"),
    (112, "上市公司基本信息"),
    (193, "上市公司管理层"),
    (194, "管理层薪酬和持股"),
    (375, "北交所新旧代码对照"),
    (123, "IPO新股上市"),
    (262, "股票历史列表"),
    # 行情数据
    (27, "历史日线"),
    (372, "实时日线"),
    (370, "历史分钟"),
    (374, "实时分钟"),
    (144, "周线行情"),
    (145, "月线行情"),
    (146, "复权行情"),
    (336, "周月线行情每日更新"),
    (365, "周月线复权行情每日更新"),
    (28, "复权因子"),
    (32, "每日指标"),
    (109, "通用行情接口"),
    (183, "每日涨跌停价格"),
    (214, "每日停复牌信息"),
    (48, "沪深股通十大成交股"),
    (49, "港股通十大成交股"),
    (196, "港股通每日成交统计"),
    (197, "港股通每月成交统计"),
    (255, "备用行情"),
    # 财务数据
    (33, "利润表"),
    (36, "资产负债表"),
    (44, "现金流量表"),
    (45, "业绩预告"),
    (46, "业绩快报"),
    (103, "分红送股数据"),
    (79, "财务指标数据"),
    (80, "财务审计意见"),
    (81, "主营业务构成"),
    (162, "财报披露日期表"),
    # 参考数据
    (61, "前十大股东"),
    (62, "前十大流通股东"),
    (110, "股权质押统计"),
    (111, "股权质押明细"),
    (124, "股票回购"),
    (160, "限售股解禁"),
    (161, "大宗交易"),
    (166, "股东人数"),
    (175, "股东增减持"),
    # 特色数据
    (292, "券商盈利预测"),
    (293, "每日筹码及胜率"),
    (294, "每日筹码分布"),
    (328, "股票技术面因子"),
    (295, "中央结算系统持股统计"),
    (274, "中央结算系统持股明细"),
    (188, "沪深股通持股明细"),
    (399, "AH股比价"),
    (275, "机构调研数据"),
    (267, "券商月度金股"),
    # 两融及转融通
    (58, "融资融券交易汇总"),
    (59, "融资融券交易明细"),
    (326, "融资融券标的盘前"),
    (331, "转融资交易汇总"),
    # 资金流向
    (170, "个股资金流向"),
    (348, "个股资金流向THS"),
    (349, "个股资金流向DC"),
    (371, "板块资金流向THS"),
    (343, "行业资金流向THS"),
    (344, "板块资金流向DC"),
    (345, "大盘资金流向DC"),
    (47, "沪深港通资金流向"),
    # 打板专题
    (106, "龙虎榜每日统计"),
    (107, "龙虎榜机构交易"),
    (298, "涨跌停和炸板数据"),
    (259, "同花顺行业概念板块"),
    (260, "同花顺概念和行业指数行情"),
    (261, "同花顺行业概念成分"),
    (362, "东方财富概念板块"),
    (363, "东方财富概念成分"),
    (311, "市场游资最全名录"),
    (312, "游资交易每日明细"),
    # ETF专题
    (385, "ETF基本信息"),
    (386, "ETF基准指数"),
    (387, "ETF历史分钟"),
    (127, "ETF日线行情"),
    (199, "ETF复权因子"),
    (408, "ETF份额规模"),
    # 指数专题
    (94, "指数基本信息"),
    (95, "指数日线行情"),
    (171, "指数周线行情"),
    (172, "指数月线行情"),
    (96, "指数成分和权重"),
    (128, "大盘指数每日指标"),
    (181, "申万行业分类"),
    (335, "申万行业成分分级"),
    (327, "申万行业指数日行情"),
    (373, "中信行业成分"),
    (308, "中信行业指数日行情"),
    (211, "国际主要指数"),
    (215, "沪深市场每日交易统计"),
    # 公募基金
    (19, "基金列表"),
    (118, "基金管理人"),
    (208, "基金经理"),
    (207, "基金规模"),
    (119, "基金净值"),
    (120, "基金分红"),
    (121, "基金持仓"),
    # 期货数据
    (135, "期货合约信息"),
    (137, "期货交易日历"),
    (138, "期货日线行情"),
    (337, "期货周月线行情"),
    (140, "期货仓单日报"),
    (141, "期货每日结算参数"),
    (139, "期货每日持仓排名"),
    (155, "南华期货指数行情"),
    (189, "期货主力与连续合约"),
    (368, "期货合约涨跌停价格"),
    # 现货数据
    (284, "上海黄金基础信息"),
    (285, "上海黄金现货日行情"),
    # 期权数据
    (158, "期权合约信息"),
    (159, "期权日线行情"),
    (341, "期权分钟行情"),
    # 债券专题
    (185, "可转债基础信息"),
    (186, "可转债发行"),
    (269, "可转债赎回信息"),
    (305, "可转债票面利率"),
    (187, "可转债行情"),
    (246, "可转债转股价变动"),
    (247, "可转债转股结果"),
    (256, "债券回购日行情"),
    (201, "国债收益率曲线"),
    # 外汇数据
    (178, "外汇基础信息"),
    (179, "外汇日线行情"),
    # 港股数据
    (191, "港股基础信息"),
    (250, "港股交易日历"),
    (192, "港股日线行情"),
    (339, "港股复权行情"),
    (304, "港股分钟行情"),
    (389, "港股利润表"),
    (390, "港股资产负债表"),
    (391, "港股现金流量表"),
    (388, "港股财务指标数据"),
    # 美股数据
    (252, "美股基础信息"),
    (253, "美股交易日历"),
    (254, "美股日线行情"),
    (338, "美股复权行情"),
    (394, "美股利润表"),
    (395, "美股资产负债表"),
    (396, "美股现金流量表"),
    (393, "美股财务指标数据"),
    # 宏观经济
    (149, "Shibor利率"),
    (150, "Shibor报价数据"),
    (151, "LPR贷款基础利率"),
    (152, "Libor利率"),
    (153, "Hibor利率"),
    (173, "温州民间借贷利率"),
    (227, "国内生产总值GDP"),
    (228, "居民消费价格指数CPI"),
    (245, "工业生产者出厂价格指数PPI"),
    (242, "货币供应量月"),
    (310, "社融增量月度"),
    (325, "采购经理指数PMI"),
    (219, "美国国债收益率曲线"),
    # 大模型语料专题
    (406, "国家政策库"),
    (415, "券商研究报告"),
    (143, "新闻快讯"),
    (195, "新闻通讯长篇"),
    (154, "新闻联播文字稿"),
    (176, "上市公司公告"),
    # 财富管理
    (265, "各渠道公募基金销售保有规模占比"),
    (266, "销售机构公募基金销售保有规模"),
]

OUTPUT_DIR = "docs"


def extract_doc_content(html: str) -> str:
    """从 Tushare HTML 页面提取文档主体内容并转为 Markdown"""
    soup = BeautifulSoup(html, "html.parser")

    # 文档主内容在 class="right-content" 或 id="doc_content" 中
    content_div = (
        soup.find("div", class_="right-content")
        or soup.find("div", id="doc_content")
        or soup.find("div", class_="document-content")
    )

    if not content_div:
        # 备选: 取 main 或 body
        content_div = soup.find("main") or soup.body

    if not content_div:
        return ""

    # 移除不需要的元素
    for tag in content_div.find_all(["script", "style", "nav", "footer"]):
        tag.decompose()

    # 转换为 Markdown
    markdown = md(str(content_div), heading_style="ATX", strip=["img"])

    # 清理
    markdown = re.sub(r"\n{3,}", "\n\n", markdown)
    markdown = markdown.strip()

    return markdown


async def fetch_page(
    client: httpx.AsyncClient,
    doc_id: int,
    title: str,
    semaphore: asyncio.Semaphore,
) -> tuple[int, str, str | None]:
    """获取单个文档页面"""
    async with semaphore:
        url = f"https://tushare.pro/document/2?doc_id={doc_id}"
        try:
            resp = await client.get(url, timeout=20)
            resp.raise_for_status()
            content = extract_doc_content(resp.text)
            if content and len(content) > 50:
                return (doc_id, title, content)
            else:
                print(f"  [WARN] {doc_id} {title}: 内容过短/为空", file=sys.stderr)
                return (doc_id, title, None)
        except Exception as e:
            print(f"  [ERROR] {doc_id} {title}: {e}", file=sys.stderr)
            return (doc_id, title, None)


async def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    total = len(DOC_PAGES)
    print(f"开始爬取 {total} 个文档页面...")

    # 并发5，避免给 Tushare 服务器压力
    semaphore = asyncio.Semaphore(5)

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Accept": "text/html",
    }

    async with httpx.AsyncClient(headers=headers, follow_redirects=True) as client:
        tasks = [fetch_page(client, doc_id, title, semaphore) for doc_id, title in DOC_PAGES]

        results = []
        done = 0
        for coro in asyncio.as_completed(tasks):
            doc_id, title, content = await coro
            done += 1
            if content:
                safe_title = re.sub(r'[/\\:*?"<>|]', '_', title)
                filename = f"{OUTPUT_DIR}/{doc_id:04d}_{safe_title}.md"
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(f"# {title}\n\n")
                    f.write(f"文档ID: {doc_id}\n")
                    f.write(f"URL: https://tushare.pro/document/2?doc_id={doc_id}\n\n---\n\n")
                    f.write(content)
                results.append((doc_id, title, True))
                print(f"  [{done}/{total}] ✓ {title} (doc_id={doc_id})")
            else:
                results.append((doc_id, title, False))
                print(f"  [{done}/{total}] ✗ {title} (doc_id={doc_id})")

    success = sum(1 for _, _, ok in results if ok)
    print(f"\n完成! 成功: {success}/{total}")

    # 生成汇总索引
    with open(f"{OUTPUT_DIR}/_index.md", "w", encoding="utf-8") as f:
        f.write("# Tushare Pro API 文档索引\n\n")
        f.write(f"爬取时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"成功: {success}/{total}\n\n")
        for doc_id, title, ok in sorted(results, key=lambda x: x[0]):
            status = "✓" if ok else "✗"
            f.write(f"- [{status}] {title} (doc_id={doc_id})\n")


if __name__ == "__main__":
    asyncio.run(main())
