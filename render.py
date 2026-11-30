"""从公开证据生成 GitHub README。仅依赖 Python 标准库。"""
import json
import csv
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
KINDS = {"确定性", "有界错随机", "零错期望", "经典随机采样"}


def source_url(value):
    url = urlsplit(value)
    if url.scheme != "https" or not url.netloc or any(c in value for c in "\n\r ()"):
        raise ValueError(f"来源需要公开 HTTPS 链接：{value}")
    return value


def render(wager):
    reviewed = date.fromisoformat(wager["reviewed"])
    deadline = date.fromisoformat(wager["deadline"])
    cutoff = min(reviewed, deadline)
    resolution = wager["p_vs_np"]
    solved = None
    if resolution is not None:
        if resolution["result"] not in {"P=NP", "P≠NP"}:
            raise ValueError("未知的 P vs NP 结论")
        source_url(resolution["source"])
        day = date.fromisoformat(resolution["date"])
        if day <= cutoff:
            solved = resolution
            cutoff = day

    tasks = wager["roster"]
    ids = {task["id"] for task in tasks}
    if len(ids) != len(tasks) or not tasks:
        raise ValueError("清单应非空且编号唯一")
    proofs = {key: [] for key in ids}
    for item in wager["evidence"]:
        if item["id"] not in ids or item["type"] not in KINDS:
            raise ValueError(f"未知编号或算法类型：{item}")
        source_url(item["source"])
        first = date.fromisoformat(item["date"])
        end = date.fromisoformat(item["withdrawn"]) if item.get("withdrawn") else None
        if end is not None and end < first:
            raise ValueError("撤回日期早于证据日期")
        if first <= cutoff and (end is None or cutoff < end):
            proofs[item["id"]].append(item)

    n = len(tasks)
    needed = (4 * n + 4) // 5
    confirmed = sum(bool(records) for records in proofs.values())
    deterministic = sum(any(r["type"] == "确定性" for r in records) for records in proofs.values())
    bar = "▰" * confirmed + "▱" * (n - confirmed)
    if solved and solved["result"] == "P=NP":
        state = "P=NP 已获严格证明，直接获胜"
    elif confirmed >= needed:
        state = "已达到 80% 获胜线"
    elif solved or reviewed >= deadline:
        state = "已结算，未达获胜线"
    else:
        state = "进行中"
    lines = [
        "# AI 能在 2027 年底前消除大部分量子计算优势吗？",
        "",
        f"**赌注：{wager['stake']}。** 最近核查于 {reviewed.isoformat()}。",
        "",
        f"**{research_links()}**。下方进度条暂按原研究表建议的 {n} 个问题族计分。",
        "",
        "[重要度排名与逐项理由](PRIORITIES.md) · [完整数据 CSV](data/tasks.csv) · [文献覆盖与去重规则](COVERAGE.md) · [变更日志](data/audit-history.csv)",
        "",
        f"**{state} · 当前 {confirmed}/{n}（{confirmed/n:.2%}） · 获胜线 {needed}/{n}（至少 80%）**",
        "",
        f"`{bar}`　每格一个问题族，实心表示已有符合口径的经典多项式时间证明。",
        "",
        f"| 确定性已确认 | 含合格随机算法 | 距 80% 尚缺 |",
        "| ---: | ---: | ---: |",
        f"| {deterministic}/{n} | {confirmed}/{n} | {max(0, needed-confirmed)} 项 |",
        "",
        "## 赌约规则",
        "",
        f"- 到 **{deadline.isoformat()}** 或 P vs NP 获得严格解决之日结算，以先发生者为准。",
        "- **P=NP** 得到严格数学证明，直接获胜。若证明 **P≠NP**，按当天已有证据结算，获胜线仍为 **至少 80%**。",
        "- 按原任务的输入比特长度、承诺、近似误差、成功概率和输出计时。历史证明和常数极大的多项式算法均可计分，计分不限制发现者。",
        "- 有界错随机、零错期望、经典随机采样分别标记。依赖未证假设的算法、准多项式及次指数上界均不计分。同一问题的算法变体只计一次。",
        "",
        f"## 建议计分的 {n} 项",
        "",
        "目前展示原研究表建议的 15 项，双方是否已冻结清单及随机算法口径仍待确认。Q016 暂按主要的经典输入 SIS∞ 任务计分；若双方约定整行还包括量子态输入变体，该项应暂计零分。",
        "",
        "| 编号 | 问题 | 公开计分口径 | 可核验证据 |",
        "| --- | --- | --- | --- |",
    ]
    for task in tasks:
        links = "、".join(f"[{r['type']}]({r['source']})" for r in proofs[task["id"]])
        lines.append(f"| {task['id']} | {task['name']} | {task['scope']} | {links or '待证'} |")
    lines.extend(["", "## 证据记录", ""])
    if solved:
        lines.append(f"- {solved['date']} · [{solved['result']} 的证明]({solved['source']})")
    for item in sorted(wager["evidence"], key=lambda r: r["date"], reverse=True):
        if date.fromisoformat(item["date"]) > cutoff:
            continue
        withdrawn = item.get("withdrawn")
        suffix = f"（{withdrawn} 撤回）" if withdrawn and date.fromisoformat(withdrawn) <= cutoff else ""
        lines.append(f"- {item['date']} · **{item['id']}** · {item['note']}{suffix} [原文]({item['source']})")
    lines.extend(["", "如有新证明，可提交 Issue 并附原始论文、定理编号、适用参数与随机性。维护者更新 [计分数据](wager.json) 后，由脚本重新生成此页。", ""])
    return "\n".join(lines)


def research_links():
    with (ROOT / "data" / "tasks.csv").open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream))
    original = sum(row["范围"] == "原清单" for row in records)
    return f"研究库 {len(records)} 项：[原清单 {original} 项](CATALOG.md) · [扩展 {len(records)-original} 项](EXTENSIONS.md)"


if __name__ == "__main__":
    data = json.loads((ROOT / "wager.json").read_text(encoding="utf-8"))
    (ROOT / "README.md").write_text(render(data), encoding="utf-8")

