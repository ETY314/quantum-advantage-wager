"""将公开来源中的新候选资料追加到 GitHub 研究动态。"""
import csv
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FEED = ROOT / "UPDATES.md"
SHANGHAI = timezone(timedelta(hours=8))
HEADER = """# 新研究动态

每天北京时间 17:25 计划检查 arXiv 和 Google Cogentic、Anthropic formal-math、OpenAI 数学预印本仓库。按[全库主题词](data/watch-topics.csv)匹配论文标题和摘要，每个论文版本只登记一次。官方仓库按提交标题匹配；未能定位到具体编号的官方数学更新仍会列出。下面的日期为收录日，括号内是来源日期。

这些是供复核的原始线索。赌约得分仍以[计分板](README.md)登记的同口径证明为准。[查看自动任务运行记录](../../actions/workflows/research.yml)
"""
TOPICS = {
    "量子优势与经典模拟": r"dequanti[sz]|quantum[- ]inspired|quantum (?:computational )?(?:advantage|supremacy|speed[- ]?up)|classical(?:ly)? (?:efficient(?:ly)? )?simulat(?:e|ion|able|ing).{0,48}quantum|boson sampling|random circuit sampling|decoded quantum interferometry",
    "复杂性与数论": r"\b(?:promise)?BQP\b|\bDQC1\b|\bQMA[- ](?:hard|complete)|\bP\s*(?:vs\.?|versus|=|≠|!=|\\neq)\s*NP\b|integer factori[sz]ation|integer factoring|discrete logarithm|prime factorization|short integer solution",
    "算法与物理模拟": r"quantum algorithm.{0,65}(?:hamiltonian|ground.state|linear system|lattice|cryptograph|chemistry)|(?:classical algorithm|dequanti[sz]ation).{0,65}(?:spectral sum|quantum|lattice|hamiltonian)|(?:quantum|classical) algorithm.{0,45}learning with errors",
}
PATTERNS = {name: re.compile(pattern, re.I) for name, pattern in TOPICS.items()}
REPOSITORIES = {
    "Google · Cogentic": ("google-research/google-research", "cogentic_research_papers"),
    "Anthropic · formal-math": ("anthropics/formal-math", ""),
    "OpenAI · 数学预印本": ("openai/math", "preprints"),
}
PAPER_ID = re.compile(r"(?:\d{4}\.\d{4,5}|[a-z][a-z0-9.-]*/\d{7})v\d+", re.I)


def fetch(url):
    headers = {"User-Agent": "quantum-advantage-wager/1 (+https://github.com/ETY314/quantum-advantage-wager)"}
    if url.startswith("https://api.github.com/") and os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=35) as response:
                return response.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(3 ** (attempt + 1))


def tracking_patterns():
    with (ROOT / "data" / "tasks.csv").open(encoding="utf-8-sig", newline="") as stream:
        expected = {row["编号"] for row in csv.DictReader(stream)}
    with (ROOT / "data" / "watch-topics.csv").open(encoding="utf-8-sig", newline="") as stream:
        terms = list(csv.DictReader(stream))
    if len(terms) != len(expected) or {row["id"] for row in terms} != expected:
        raise ValueError("全库项目与检索词编号不一致")
    return {row["id"]: re.compile(r"\b(?:" + "|".join(
        re.escape(term).replace(r"\ ", r"[\s-]+").replace(r"\-", r"[\s-]+")
        for term in row["terms"].split("|")) + r")(?:s|es)?\b", re.I) for row in terms}


def project_links(text, patterns):
    return " ".join(
        f"[{key}]({'CATALOG.md' if key.startswith('Q') else 'EXTENSIONS.md'}#{key.lower()})"
        for key, pattern in patterns.items() if pattern.search(text))


def papers(category, patterns):
    channel = ET.fromstring(fetch("https://rss.arxiv.org/rss/" + category)).find("channel")
    if channel is None or not channel.findtext("title"):
        raise ValueError("arXiv RSS 格式异常")
    for item in channel.findall("item"):
        title = item.findtext("title", "").strip()
        description = item.findtext("description", "")
        haystack = " ".join((title + " " + description).split())
        topics = [key for key, pattern in PATTERNS.items() if pattern.search(haystack)]
        projects = project_links(haystack, patterns)
        if not topics and not projects:
            continue
        guid = item.findtext("guid", "").removeprefix("oai:arXiv.org:")
        if not PAPER_ID.fullmatch(guid):
            match = re.search(r"arXiv:([^\s]+)", description)
            guid = match.group(1) if match else ""
        if not title or not PAPER_ID.fullmatch(guid):
            raise ValueError("无法识别论文标题或版本号")
        date = parsedate_to_datetime(item.findtext("pubDate") or channel.findtext("pubDate")).date()
        label = " · ".join(filter(None, ["arXiv", "、".join(topics), projects]))
        yield "https://arxiv.org/abs/" + guid, title, label, date.isoformat()


def commits(label, repo, path, since, patterns):
    page = 1
    while True:
        query = {"since": since.isoformat(), "per_page": 100, "page": page}
        if path:
            query["path"] = path
        url = f"https://api.github.com/repos/{repo}/commits?" + urllib.parse.urlencode(query)
        entries = json.loads(fetch(url))
        if not isinstance(entries, list):
            raise ValueError("GitHub 提交列表格式异常")
        for entry in entries:
            sha = entry["sha"]
            if not re.fullmatch(r"[0-9a-f]{40}", sha):
                raise ValueError("无效的提交编号")
            commit = entry["commit"]
            title = commit["message"].splitlines()[0]
            projects = project_links(title, patterns)
            yield f"https://github.com/{repo}/commit/{sha}", title, " · ".join(filter(None, [label, projects])), commit["committer"]["date"][:10]
        if len(entries) < 100:
            return
        page += 1


def md_title(value):
    plain = " ".join(value.split())[:240]
    return re.sub(r"([\\`*_\[\]~])", r"\\\1", html.escape(plain)).replace("@", "&#64;")


def main():
    now = datetime.now(timezone.utc)
    previous = FEED.read_text(encoding="utf-8") if FEED.exists() else HEADER
    known = set(re.findall(r"\]\((https://[^)\s]+)\)", previous))
    patterns = tracking_patterns()
    categories = ("quant-ph", "cs.CC", "cs.CR", "cs.DS", "math.NT", "cs.LG", "cs.IT", "math.CO", "cond-mat.str-el", "physics.chem-ph")
    sources = [(name, papers(name, patterns)) for name in categories]
    for label, (repo, path) in REPOSITORIES.items():
        sources.append((label, commits(label, repo, path, now - timedelta(days=7), patterns)))
    fresh = {}
    errors = []
    for name, source in sources:
        try:
            for url, title, label, date in source:
                if url not in known:
                    fresh[url] = (date, label, title)
        except (OSError, ValueError, KeyError, ET.ParseError) as error:
            errors.append(f"{name}: {error}")
    if fresh:
        lines = [f"## {now.astimezone(SHANGHAI).date().isoformat()}", ""]
        for url, (date, label, title) in sorted(fresh.items(), key=lambda p: (p[1][0], p[0]), reverse=True):
            lines.append(f"- {label}（{date}） · [{md_title(title)}]({url})")
        _, separator, archive = previous.partition("\n## ")
        older = "\n## " + archive if separator else ""
        FEED.write_text(HEADER.rstrip() + "\n\n" + "\n".join(lines) + "\n" + older, encoding="utf-8")
    elif not FEED.exists():
        FEED.write_text(HEADER, encoding="utf-8")
    print(f"新增 {len(fresh)} 条；来源成功 {len(sources)-len(errors)}/{len(sources)}。", flush=True)
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
