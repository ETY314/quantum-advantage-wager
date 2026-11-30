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
    blocks = confirmed * 25 // n
    bar = "▰" * blocks + "▱" * (25 - blocks)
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
        f"**{research_links()}**。2026-11-30 起，公开赌约对这 {n} 个项目一项一票，研究重要度不加权。",
        "",
        "[新研究自动推送](UPDATES.md) · 每天北京时间 17:25 检索新论文和官方数学仓库，发现新记录后自动发布。",
        "",
        "[重要度排名与逐项理由](PRIORITIES.md) · [完整数据 CSV](data/tasks.csv) · [文献覆盖与去重规则](COVERAGE.md) · [变更日志](data/audit-history.csv)",
        "",
        f"**{state} · 当前 {confirmed}/{n}（{confirmed/n:.2%}） · 获胜线 {needed}/{n}（至少 80%）**",
        "",
        f"`{bar}`　每格代表 4 个百分点，整数票数以表格为准。",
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
        f"## 全部 {n} 项计分明细",
        "",
        "按项目发起人确认的全库口径，原来的 15 项只是历史标签。分子是已核对并登记的下限，包含经典对照及原任务本身就有的承诺。仅限特例的定理须覆盖该行的完整定义；一个问题的多个证明只记一次。资源受限任务保留原访问模型：同一接口下已有总时间多项式，不代表原量子查询次数或通信优势消失。",
        "",
        "证据记录中的 2026-11-30 可表示本次历史基线的核验日。项目收录、论文数量、同一工具的多个实现和重要度均不会自动增加分数。旧的 1/15 进度及其概率预测只对应旧清单。",
        "",
        "| 编号 | 问题 | 公开计分口径 | 可核验证据 |",
        "| --- | --- | --- | --- |",
    ]
    for task in tasks:
        links = "、".join(f"[{r['type']}]({r['source']})" for r in proofs[task["id"]])
        scope = task["scope"].replace("|", "\\|")
        lines.append(f"| {task['id']} | {task['name']} | {scope} | {links or '未登记同口径得分'} |")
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

