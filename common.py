"""What both tables need: reading the site's public files, filling a place in a README, writing a CSV, drawing the chart. Standard library only."""
import csv
import io
import re
import urllib.request
from datetime import datetime
from pathlib import Path

SITE = "https://ticklisting.com"


def fetch(path: str) -> str:
    r = urllib.request.Request(SITE + path, headers={"User-Agent": "ticklisting-open-tables/1.0"})
    with urllib.request.urlopen(r, timeout=60) as f:
        return f.read().decode("utf-8")


def source(folder: Path | None, name: str, path: str) -> str:
    """A public file of the site, or a copy of it in a folder."""
    return (folder / name).read_text(encoding="utf-8") if folder else fetch(path)


def cell(s: str) -> str:
    """Nothing in a table can end the cell or start a tag: coins come out of posts somebody else wrote."""
    return re.sub(r"[|<>`\[\]()\r\n]", " ", s).strip()


def when(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def clock(iso: str) -> str:
    """2026-12-23 06:50:01.101"""
    return when(iso).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def put(text: str, name: str, body: str) -> str:
    new, n = re.subn(rf"(<!-- {name} -->\n).*?(<!-- /{name} -->)", lambda m: f"{m.group(1)}{body}\n{m.group(2)}", text, flags=re.S)
    if n != 1:
        raise SystemExit(f"README has no place for {name}")
    return new


def write(file: Path, head: list[str], rows: list[list], least: int) -> None:
    before = sum(1 for _ in csv.reader(io.StringIO(file.read_text(encoding="utf-8")))) - 1 if file.exists() else 0
    # a half answer must not replace what is there
    if len(rows) < max(least, before * 0.95):
        raise SystemExit(f"{file.name}: only {len(rows)} rows, there were {before}: nothing written")
    file.parent.mkdir(exist_ok=True)
    with file.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([head, *rows])
    print(f"{file.name}: {len(rows)} rows, {before} before")


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def chart(title: str, sub: str, start: str, points: list[tuple[str, float, str]], foot: str, down: bool = False) -> str:
    """One line from the notice on, a value at every moment. A card with its own dark ground, so it reads the same on a light and on a dark page. `points`: (moment, %, how many coins)."""
    w, h, left, right, top, bottom = 1200, 620, 70, 60, 170, 480
    most = max(v for _, v, _ in points)
    step = next(s for s in (1, 2, 5, 10, 20, 50, 100, 200) if most / s <= 5)
    high = step * (int(most / step) + 1)
    if down and (high - most) / high * (bottom - top) < 50:  # the last figure stands below its point: room for it above the names of the moments
        high += step
    x = lambda i: left + 70 + i * (w - left - right - 110) / len(points)  # noqa: E731
    y = lambda v: (top + (bottom - top) * v / high) if down else (bottom - (bottom - top) * v / high)  # noqa: E731
    dots = [(x(0), y(0))] + [(x(i + 1), y(v)) for i, (_, v, _) in enumerate(points)]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}" font-family="system-ui, -apple-system, Segoe UI, Roboto, Apple SD Gothic Neo, Noto Sans KR, sans-serif">',
        f"<title>{esc(title)}</title><desc>{esc('; '.join(f'{n}: {v:.1f}% ({c})' for n, v, c in points))}</desc>",
        f'<rect width="{w}" height="{h}" rx="20" fill="#04130d"/>',
        f'<text x="{left}" y="66" fill="#eef7f2" font-size="34" font-weight="650">{esc(title)}</text><text x="{left}" y="104" fill="#a9c2b7" font-size="21">{esc(sub)}</text>',
    ]
    for k in range(0, high + 1, step):
        out.append(f'<line x1="{left + 50}" x2="{w - right}" y1="{y(k):.1f}" y2="{y(k):.1f}" stroke="#1b3a2e" stroke-width="{2 if k == 0 else 1}"/><text x="{left + 36}" y="{y(k) + 7:.1f}" fill="#8fa99d" font-size="19" text-anchor="end">{k}%</text>')
    out.append('<polyline fill="none" stroke="#3bd69c" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in dots) + '"/>')
    out.append(f'<circle cx="{dots[0][0]:.1f}" cy="{dots[0][1]:.1f}" r="6" fill="#8fa99d" stroke="#04130d" stroke-width="3"/><text x="{dots[0][0]:.1f}" y="{bottom + 42}" fill="#eef7f2" font-size="21" text-anchor="middle">{esc(start)}</text>')
    for (a, b), (name, v, n) in zip(dots[1:], points):
        out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="8" fill="#3bd69c" stroke="#04130d" stroke-width="3"/><text x="{a:.1f}" y="{b + (38 if down else -20):.1f}" fill="#eef7f2" font-size="25" font-weight="650" text-anchor="middle">{v:.1f}%</text>')
        out.append(f'<text x="{a:.1f}" y="{bottom + 42}" fill="#eef7f2" font-size="21" text-anchor="middle">{esc(name)}</text><text x="{a:.1f}" y="{bottom + 70}" fill="#8fa99d" font-size="17" text-anchor="middle">{esc(n)}</text>')
    out.append(f'<text x="{left}" y="{h - 28}" fill="#8fa99d" font-size="17">{esc(foot)}</text></svg>')
    return "\n".join(out) + "\n"
