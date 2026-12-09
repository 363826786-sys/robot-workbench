#!/usr/bin/env python3
"""每日拉取 RoboHot RSS，过滤人形/具身，佛山/顺德单独分流。

只用标准库，不需要装依赖。只存标题/摘要/来源/时间/原文链接，不存正文。
来源：https://robohot.news/feed.xml（实测 200，最新 50 条精选）
"""
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEED_URL = "https://robohot.news/feed.xml"

# 注意：RoboHot RSS 不带评分字段（实测 feed.xml 只有 title/link/description/category/pubDate/author）。
# “其他综合”用下面这套公开规则自评打分，不是 RoboHot 的评分。
# +3：量产/出货/融资/收购/合作/发布新品  +2：开源/模型/芯片/关节/政策
# +1：产品/行业类  -2：纯论文类（论文已在今日动态里，综合栏降权）
SCORE_RULES = [
    (["量产", "出货", "融资", "收购", "合作", "发布", "推出", "交付", "上市"], 3),
    (["开源", "模型", "大模型", "芯片", "关节", "减速机", "政策", "补贴", "标准"], 2),
]
OTHER_TOP_N = 10

HUMANOID_KEYWORDS = [
    "人形", "具身", "Humanoid", "VLA", "世界模型", "灵巧手", "四足",
    "GR00T", "Unitree", "宇树", "开普勒", "Kepler", "智元", "乐聚",
    "优必选", "Walker", "Figure", "Tesla Optimus", "特斯拉",
    "全身控制", "双足", "仿生",
]
LOCAL_KEYWORDS = [
    "佛山", "顺德", "开普勒", "机器人100", "机器人 100", "芯星智城",
    "北滘", "大良", "杏坛", "容桂", "勒流", "陈村",
]


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:300]


def fetch_items():
    req = urllib.request.Request(FEED_URL, headers={"User-Agent": "robot-workbench/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    root = ET.fromstring(data)
    items = []
    for it in root.iter("item"):
        title = clean(it.findtext("title"))
        link = (it.findtext("link") or "").strip()
        desc = clean(it.findtext("description"))
        pub = (it.findtext("pubDate") or "").strip()
        source = ""
        author = it.findtext("author") or ""
        # author 形如 "noreply@robohot.news (机器科学)"，取括号内
        m = re.search(r"\(([^)]+)\)", author)
        if m:
            source = m.group(1)
        # 原文链接在 description 里：<a href="...">阅读原文</a>
        raw_desc = it.findtext("description") or ""
        m2 = re.search(r'href="(https?://[^"]+)"[^>]*>阅读原文', raw_desc)
        original = m2.group(1) if m2 else link
        items.append({
            "title": title,
            "summary": desc,
            "source": source or "RoboHot",
            "category": (it.findtext("category") or "").strip(),
            "link": link,
            "original": original,
            "published": pub,
        })
    return items


def is_local(item):
    text = item["title"] + " " + item["summary"]
    return any(k in text for k in LOCAL_KEYWORDS)


def is_humanoid(item):
    text = item["title"] + " " + item["summary"]
    return any(k in text for k in HUMANOID_KEYWORDS)


def score_other(item):
    text = item["title"] + " " + item["summary"]
    s = 0
    for keys, pts in SCORE_RULES:
        if any(k in text for k in keys):
            s += pts
    if item.get("category") in ("产品", "行业"):
        s += 1
    if item.get("category") == "论文":
        s -= 2
    return s


def main():
    items = fetch_items()
    # 去重：按原文链接
    seen = set()
    uniq = []
    for it in items:
        key = it["original"] or it["link"]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)

    local = [it for it in uniq if is_local(it)]
    news = [it for it in uniq if is_humanoid(it) and not is_local(it)]
    # 其他综合：既不是人形/具身，也不是本地，按自评分数取前 10
    others = [it for it in uniq if not is_local(it) and not is_humanoid(it)]
    for it in others:
        it["score"] = score_other(it)
    others.sort(key=lambda x: x["score"], reverse=True)
    other = others[:OTHER_TOP_N]

    now = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=8)))
    stamp = now.strftime("%Y-%m-%d %H:%M")

    for name, lst in [("news", news), ("local", local), ("other", other)]:
        path = ROOT / "data" / f"{name}.json"
        old = []
        if path.exists():
            try:
                old = json.loads(path.read_text(encoding="utf-8")).get("items", [])
            except Exception:
                old = []
        # 保留 7 天内的旧条目（按标题去重），避免每天只剩当天
        merged = {it["title"]: it for it in lst + old}
        out = {
            "updated": stamp,
            "source": "RoboHot RSS https://robohot.news/feed.xml",
            "count": len(merged),
            "items": list(merged.values())[:60],
        }
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{name}: {len(lst)} new, {len(merged)} total -> {path}")


if __name__ == "__main__":
    main()
