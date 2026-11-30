"""根据可下载的研究数据库生成 GitHub 目录；仅依赖标准库。"""
import csv
from collections import Counter
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "tasks.csv"
SCORES = ("理论", "覆盖", "现实")


def read_tasks():
    with DATA.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    seen = set()
    changed = False
    for row in rows:
        key = row["编号"]
        if key in seen:
            raise ValueError(f"编号重复：{key}")
        seen.add(key)
        points = [int(row[field]) for field in SCORES]
        if any(p not in range(4) for p in points):
            raise ValueError(f"{key} 分项必须在 0–3 之间")
        if not all(row[field].strip() for field in ("评分理由", "主要来源", "审计日期", "输入输出精度及承诺")):
            raise ValueError(f"{key} 缺少研究记录")
        total = f"{10 * sum(points) / 9:.1f}"
        if row["重要度"] != total:
            row["重要度"] = total
            changed = True
    if changed:
        with DATA.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n", quoting=csv.QUOTE_ALL)
            writer.writeheader()
            writer.writerows(rows)
    return rows


def md(text):
    return text.replace("|", "\\|").replace("\n", " ")


def sources(row):
    main = row["主要来源"]
    extra = row["补充来源"]
    return f"[原文]({main})" + (f" · [补充]({extra})" if extra and extra != main else "")


def write_doc(name, lines):
    (ROOT / name).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def make_catalog(rows, original):
    name = "CATALOG.md" if original else "EXTENSIONS.md"
    label = "原清单" if original else "扩展清单"
    dates = sorted({r["审计日期"] for r in rows})
    dates_text = dates[0] if len(dates) == 1 else dates[0] + " 至 " + dates[-1]
    notes = ("保留原 Excel 编号 Q001–Q103。「原表计分」是原表建议的票位。"
             if original else "X 编号覆盖遗漏任务、独立资源和关键特例。此处 45 项已全部纳入 148 项赌约分母，原表标记仅供溯源。")
    lines = [f"# {label} · {len(rows)} 项量子算法与计算任务", "",
             f"审计日期：{dates_text}。{notes}", "",
             "[当前计分](README.md) · [全库重要度](PRIORITIES.md) · [完整数据 CSV](data/tasks.csv) · [目录覆盖与去重](COVERAGE.md)", "",
             "| 领域 | 记录数 |", "| --- | ---: |"]
    for group, count in Counter(r["领域"] for r in rows).items():
        lines.append(f"| {group} | {count} |")
    groups = dict.fromkeys(r["领域"] for r in rows)
    for group in groups:
        lines.extend(["", f"## {group}", ""])
        for row in (r for r in rows if r["领域"] == group):
            key = row["编号"]
            lines.extend([f'<a name="{key.lower()}"></a>', "",
                          f"### {key}　{row['问题']}", "",
                          f"**{row['证据分类']}** · 重要度 {row['重要度']}/10 · 历史15项清单：{row['原表15项']}", "",
                          "| 项目 | 审计记录 |", "| --- | --- |"])
            for title, field in [("量子方法", "量子算法或模型"), ("量子复杂度", "量子复杂度与资源"),
                                 ("经典界与随机性", "经典方法与复杂度"), ("输入、输出与精度", "输入输出精度及承诺"),
                                 ("访问与限制", "访问模型与随机性")]:
                lines.append(f"| {title} | {md(row[field])} |")
            if not original:
                lines.append(f"| 相关任务 | {md(row['与原问题的关系'])} |")
            lines.extend([f"| 原始资料 | {sources(row)} |", ""])
    write_doc(name, lines)


def make_ranking(rows):
    lines = ["# 全库研究重要度", "",
             f"共 {len(rows)} 条研究记录。同一量表适用于经典对照、未解决候选、受限模型和已解决的特例。此分数表示一条记录对本研究的价值；赌约按入选问题一项一票。", "",
             "**评分方法**　理论后果、跨任务影响、现实或实验关联各 0–3 分，等权。总分 = 三项之和 × 10/9，显示一位小数。同一原始总分并列，同分内按编号排列。分数由本次审计判断；论文支撑问题事实，不为分数背书。", "",
             "| 维度 | 0 分 | 1 分 | 2 分 | 3 分 |", "| --- | --- | --- | --- | --- |",
             "| 理论后果 | 仅作常规基线 | 说明特定算法或多项式改善 | 给出重要受限分离、去量子化或候选优势 | 涉及整类复杂性、关键一般难题或其清晰完备版本 |",
             "| 跨任务影响 | 仅孤立指标 | 单个家族或直接变体 | 有具体的相邻任务、归约或可迁移基线 | 多类任务共享的原语，或有广覆盖归约 |",
             "| 现实或实验关联 | 理论构造为主 | 有明确建模或验证用途 | 对应具体应用、实验方案或算法基准 | 对应已用协议、核心计算负载或重要硬件/实验路线 |", "",
             "现实关联只衡量联系的直接程度。高分仍可能没有工程加速；晚近论文、新闻热度、是否对赌约有利以及同一论文衍生的变体数均不额外加分。若对打分有异议，可以指明哪一维和哪条证据需调整。", "",
             "[全库 CSV，可按任一维排序](data/tasks.csv) · [变更日志](data/audit-history.csv)", "",
             "| 并列名次 | 任务与证据 | 总分 /10 | 理论 | 覆盖 | 现实 | 判断理由 |", "| ---: | --- | ---: | ---: | ---: | ---: | --- |"]
    ranked = sorted(rows, key=lambda r: (-sum(int(r[k]) for k in SCORES), r["编号"]))
    pos = 1
    for _, same in groupby(ranked, key=lambda r: r["重要度"]):
        batch = list(same)
        for row in batch:
            key = row["编号"]
            doc = "CATALOG.md" if row["范围"] == "原清单" else "EXTENSIONS.md"
            lines.append(f"| {pos} | [{key} {md(row['问题'])}]({doc}#{key.lower()}) | {row['重要度']} | {row['理论']} | {row['覆盖']} | {row['现实']} | {md(row['评分理由'])} |")
        pos += len(batch)
    write_doc("PRIORITIES.md", lines)


if __name__ == "__main__":
    tasks = read_tasks()
    make_catalog([r for r in tasks if r["范围"] == "原清单"], True)
    make_catalog([r for r in tasks if r["范围"] == "扩展"], False)
    make_ranking(tasks)
