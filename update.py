#!/usr/bin/env python3
"""Fills README.md, README.ko.md, the charts and the two files in data/ from the public files of ticklisting.com. Standard library only, no key.

    python3 update.py            from the site
    python3 update.py FOLDER     from copies in a folder (first-seconds.csv, stats.json, announcements.json), for a try
"""
import csv
import io
import json
import statistics
import sys
import time
from datetime import timedelta, timezone
from pathlib import Path

from common import SITE, cell, chart, clock, fetch, put, source, when, write

HERE = Path(__file__).parent
SHOWN = 15
SEOUL = timezone(timedelta(hours=9))
#: the column of the file, and its name in English and in Korean
MOMENTS = (("change_100ms_pct", "0.1 second", "0.1초"), ("change_1s_pct", "1 second", "1초"), ("change_10s_pct", "10 seconds", "10초"), ("change_1m_pct", "1 minute", "1분"))
BOUGHT = {1: ("1 second", "1초"), 10: ("10 seconds", "10초"), 60: ("1 minute", "1분")}


def announcements() -> list[dict]:
    """Every Upbit listing of the archive, newest first."""
    out, cursor = [], None
    while True:
        page = json.loads(fetch("/api/v1/announcements?venue=upbit&kind=listing&limit=200" + (f"&cursor={cursor}" if cursor else "")))
        out += page["data"]
        cursor = page["next_cursor"]
        if not cursor:
            return out
        time.sleep(0.5)


def move(v: str | float, ko: bool = False) -> str:
    if v == "":
        return "–" if ko else "not known"
    return f"+{float(v):.1f}%" if float(v) >= 0.05 else ("상승 없음" if ko else "no rise")


def bare(v: float) -> str:
    return f"{v:.1f}%"


def upbit(stats: dict) -> dict:
    return next(r for r in stats["rows"] if r["exchange"] == "upbit" and r["side"] == "listing")


def won_of_the_year(coins: list[dict], stats: dict, won: str = "yes") -> list[dict]:
    """The coins the site's own figures stand on: a won market, the twelve months of its statistics."""
    return [r for r in coins if r["won_market"] == won and when(stats["from"]) < when(r["announced_at"]) <= when(stats["to"])]


def typical(coins: list[dict], column: str) -> tuple[float, int]:
    v = [float(r[column]) for r in coins if r[column] != ""]
    return statistics.median(v), len(v)


def figures(coins: list[dict], stats: dict) -> dict[str, tuple[float, int]]:
    """The site's own figures. The file has one decimal, so a median worked out from it may miss them by 0.1; more than that means that one of the two is not what we think it is."""
    own = upbit(stats)
    out = {k: (r["typical"], r["coins"]) for k, r in zip(("change_100ms_pct", "change_1s_pct", "change_10s_pct"), stats["upbit_first_seconds"])}
    out["change_1m_pct"] = (own["typical_end"]["1m"], own["measured"])
    year = won_of_the_year(coins, stats)
    for k, (v, _) in out.items():
        if abs(typical(year, k)[0] - v) > 0.2:
            raise SystemExit(f"{k}: the file says {typical(year, k)[0]:.1f}, the site {v}: nothing written")
    return out


def days(stats: dict) -> tuple[str, str]:
    return stats["from"][:10], stats["to"][:10]


def answer(f: dict, stats: dict) -> str:
    a, b = days(stats)
    n = [str(f[k][1]) for k, _, _ in MOMENTS]
    counts = f"{', '.join(n[:-1])} and {n[-1]}"
    m = {k: bare(v) for k, (v, _) in f.items()}
    late = {r["after_s"]: r for r in stats["late"]["rows"]}
    ten, minute = late[10], late[60]
    return "\n".join([
        f"- **How fast: {m['change_100ms_pct']} after a tenth of a second, {m['change_1s_pct']} after 1 second, {m['change_10s_pct']} after 10 seconds, {m['change_1m_pct']} after 1 minute.** "
        f"That is how much more the typical coin (median) costs than just before the notice, if it gets a Korean won market on Upbit, {a} to {b}, on {counts} coins.",
        f"- **Bought 10 seconds after the notice, the typical coin was worth {bare(ten['typical_hour'])} more an hour later:** {ten['higher']} of {ten['coins']} coins stood higher than the price paid, {ten['lower']} lower.",
        f"- **Bought 1 minute after it, {'nothing was left' if minute['typical_hour'] < 0.05 else bare(minute['typical_hour']) + ' was left'}:** {minute['higher']} of {minute['coins']} higher, {minute['lower']} lower.",
    ])


def answer_ko(f: dict, stats: dict) -> str:
    a, b = days(stats)
    counts = ", ".join(str(f[k][1]) for k, _, _ in MOMENTS)
    m = {k: bare(v) for k, (v, _) in f.items()}
    late = {r["after_s"]: r for r in stats["late"]["rows"]}
    ten, minute = late[10], late[60]
    return "\n".join([
        f"- **얼마나 빠른가요: 0.1초 뒤 +{m['change_100ms_pct']}, 1초 뒤 +{m['change_1s_pct']}, 10초 뒤 +{m['change_10s_pct']}, 1분 뒤 +{m['change_1m_pct']}.** "
        f"업비트 원화 마켓에 상장된 코인의 가격이 공지 직전보다 얼마나 높았는지를 보여 주는 중앙값입니다. 측정 기간은 {a}~{b}이며, 코인 수는 시점 순서대로 {counts}개입니다.",
        f"- **공지 10초 뒤에 샀다면** 공지 1시간 뒤 가격은 중앙값 기준으로 매수가보다 {bare(ten['typical_hour'])} 높았습니다. 코인 {ten['coins']}개 중 {ten['higher']}개는 매수가보다 높았고 {ten['lower']}개는 낮았습니다.",
        f"- **공지 1분 뒤에 샀다면** " + ("중앙값 기준으로 남은 상승분은 없었습니다." if minute["typical_hour"] < 0.05 else f"중앙값 기준으로 {bare(minute['typical_hour'])} 높았습니다.") + f" 코인 {minute['coins']}개 중 {minute['higher']}개는 매수가보다 높았고 {minute['lower']}개는 낮았습니다.",
    ])


def table(coins: list[dict], ko: bool = False) -> str:
    names = [n[2 if ko else 1] for n in MOMENTS]
    head = ["코인", "공지 시각(UTC)", "한국 시간", "원화 마켓"] if ko else ["Coin", "Announced (UTC)", "In Seoul", "Won market"]
    out = ["| " + " | ".join(head + names) + " |", "|---" * (len(head) + len(names)) + "|"]
    yes = {"yes": "있음", "no": "없음"} if ko else {}
    for r in coins[:SHOWN]:
        won = cell(r["won_market"])
        out.append(f"| {cell(r['coin'])} | {clock(r['announced_at'])} | {when(r['announced_at']).astimezone(SEOUL):%H:%M:%S} | {yes.get(won, won)} | " + " | ".join(move(r[k], ko) for k, _, _ in MOMENTS) + " |")
    return "\n".join(out)


def numbers(coins: list[dict], stats: dict, f: dict, ko: bool = False) -> str:
    none, left = won_of_the_year(coins, stats, "no"), upbit(stats)["left_out"]
    out = ["| 공지 감지 후 | 공지 직전 가격 대비(중앙값) | 측정한 코인 수 |" if ko else "| After our detector saw the notice | The typical coin, against the last price before it | Coins measured |", "|---|---|---|"]
    out += [f"| {n[2 if ko else 1]} | {move(f[n[0]][0], ko)} | {f[n[0]][1]} |" for n in MOMENTS]
    if left["n"]:
        fell = 2 * left["fell"] > left["n"]
        out += ["", f"공지와 함께 처음 거래가 시작된 코인 {left['n']}개는 비교할 이전 가격이 없어 제외했습니다." + (" 그중 대부분은 1시간 뒤 첫 거래 가격보다 떨어져 있었습니다." if fell else "") if ko
                else f"Coins that first traded with the notice ({left['n']}) are not in it: there was no price before to compare with" + (", and most of them stood below their first price an hour later." if fell else ".")]
    if len(none) >= 10:
        m = f"{typical(none, 'change_1m_pct')[0]:.0f}%"
        out += ["", f"원화 마켓 없이 BTC나 USDT 마켓에만 상장된 코인 {len(none)}개는 1분 뒤 상승률(중앙값)이 약 {m}로 훨씬 낮았습니다." if ko
                else f"Coins that got only Bitcoin or USDT markets ({len(none)}) moved much less: about {m} after a minute."]
    return "\n".join(out)


def too_late(stats: dict, ko: bool = False) -> str:
    l = stats["late"]
    out = [f"원화 마켓에 새로 상장된 코인, {l['from'][:10]} ~ {l['to'][:10]}:" if ko else f"Coins that got a Korean won market of their own, {l['from'][:10]} to {l['to'][:10]}:", "",
           "| 매수 시점 | 공지 1시간 뒤, 매수가 대비(중앙값) | 상승 | 하락 | 1시간 내 최고 상승률(중앙값) | 코인 수 |" if ko else "| Bought | Typical coin, an hour after the notice | Stood higher | Stood lower | Typical best price in between | Coins |", "|---|---|---|---|---|---|"]
    for r in (r for r in l["rows"] if r["after_s"] in BOUGHT):
        out.append(f"| {('공지 ' + BOUGHT[r['after_s']][1] + ' 뒤') if ko else BOUGHT[r['after_s']][0] + ' after it'} | {move(r['typical_hour'], ko)} | {r['higher']} | {r['lower']} | {move(r['best'], ko)} | {r['coins']} |")
    return "\n".join(out)


def picture(f: dict, stats: dict, ko: bool = False) -> str:
    a, b = days(stats)
    points = [(n[2 if ko else 1], f[n[0]][0], f"코인 {f[n[0]][1]}개" if ko else f"{f[n[0]][1]} coins") for n in MOMENTS]
    return (chart("업비트 상장 공지 후 가격은 얼마나 빨리 오르나", f"공지 직전 가격 대비 중앙값, 원화 마켓에 상장된 코인, {a} ~ {b}", "공지", points, "TickListing · 과거의 가격 움직임이 미래 수익을 보장하지 않습니다.") if ko
            else chart("How fast the price rises after an Upbit notice", f"Typical coin (median) against the last price before it, Korean won market, {a} to {b}", "notice", points, "TickListing · Past moves promise nothing."))


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    text, stats = source(src, "first-seconds.csv", "/listings/first-seconds.csv"), json.loads(source(src, "stats.json", "/answers/stats.json"))
    posts = json.loads((src / "announcements.json").read_text(encoding="utf-8")) if src else announcements()
    reader = csv.DictReader(io.StringIO(text))
    coins = [r for r in reader if r["exchange"] == "upbit"]
    f = figures(coins, stats)
    done = {}
    for name, ko in (("README.md", False), ("README.ko.md", True)):
        s = (HERE / name).read_text(encoding="utf-8")
        for place, body in (("answer", (answer_ko if ko else answer)(f, stats)), ("listings", table(coins, ko)), ("numbers", numbers(coins, stats, f, ko)), ("late", too_late(stats, ko))):
            s = put(s, place, body)
        done[name] = s
    keep = [c for c in reader.fieldnames if c != "exchange"]
    write(HERE / "data" / "upbit-first-seconds.csv", keep, [[r[c] for c in keep] for r in coins], 150)
    write(HERE / "data" / "upbit-listings.csv", ["announced_at", "coins", "notice", "page"], [[p["announced_at"], " ".join(p["tickers"]), p["official_url"] or "", f"{SITE}/listings/{p['id']}/"] for p in posts], 150)
    for name, s in {**done, "chart.svg": picture(f, stats), "chart.ko.svg": picture(f, stats, True)}.items():
        (HERE / name).write_text(s, encoding="utf-8")


if __name__ == "__main__":
    main()
