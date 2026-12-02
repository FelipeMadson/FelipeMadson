#!/usr/bin/env python3
"""Gera SVGs de estatísticas do GitHub (claro/escuro, PT-BR/EN) via API GraphQL."""

from __future__ import annotations

import json
import os
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from typing import Any

LOGIN = os.environ.get("GITHUB_LOGIN", "FelipeMadson")
ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
BRT = timezone(timedelta(hours=-3))

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes {
        stargazerCount
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
  }
}
"""


def get_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token.strip()
    out = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    if not out:
        raise RuntimeError("Token do GitHub ausente (defina GITHUB_TOKEN ou autentique gh).")
    return out


def fetch_github_data(login: str, token: str) -> dict[str, Any]:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "FelipeMadson-profile-stats",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def compute_metrics(user: dict[str, Any]) -> dict[str, Any]:
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]

    longest = 0
    cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0

    active_streak = 0
    for idx, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            active_streak += 1
        elif idx == 0:
            continue
        else:
            break

    last_30 = days[-30:] if len(days) >= 30 else days
    last_30_counts = [d["contributionCount"] for d in last_30]
    last_30_total = sum(last_30_counts)
    last_30_peak = max(last_30_counts) if last_30_counts else 0

    repos = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)

    lang_sizes: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_sizes[name] = lang_sizes.get(name, 0) + edge["size"]
            lang_colors[name] = edge["node"]["color"] or "#8b949e"

    total_bytes = sum(lang_sizes.values()) or 1
    ordered = sorted(lang_sizes.items(), key=lambda x: x[1], reverse=True)
    top_n = ordered[:4]
    other_bytes = sum(v for _, v in ordered[4:])

    languages: list[dict[str, Any]] = [
        {
            "name": name,
            "pct": round(size / total_bytes * 100, 1),
            "color": lang_colors[name],
        }
        for name, size in top_n
    ]
    if other_bytes > 0:
        other_pct = round(max(0.0, 100.0 - sum(l["pct"] for l in languages)), 1)
        if other_pct > 0:
            languages.append({"name": "__other__", "pct": other_pct, "color": "#6e7681"})

    now = datetime.now(BRT)
    return {
        "total_contributions": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "stars": stars,
        "current_streak": active_streak,
        "longest_streak": longest,
        "last_30_counts": last_30_counts,
        "last_30_total": last_30_total,
        "last_30_peak": last_30_peak,
        "languages": languages,
        "date_pt": now.strftime("%d/%m/%Y"),
        "date_en": now.strftime("%Y-%m-%d"),
    }


def fmt_int(value: int, lang: str) -> str:
    s = f"{value:,}"
    return s.replace(",", ".") if lang == "pt" else s


def fmt_pct(value: float, lang: str) -> str:
    s = f"{value:.1f}%"
    return s.replace(".", ",") if lang == "pt" else s


def build_smooth_path(points: list[tuple[float, float]]) -> str:
    if not points:
        return ""
    if len(points) == 1:
        x, y = points[0]
        return f"M {x:.1f} {y:.1f}"

    n = len(points)
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    deltas = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [0.0] * n
    m[0] = deltas[0]
    m[-1] = deltas[-1]
    for i in range(1, n - 1):
        if deltas[i - 1] * deltas[i] <= 0:
            m[i] = 0.0
        else:
            m[i] = (deltas[i - 1] + deltas[i]) / 2.0

    for i in range(n - 1):
        if deltas[i] == 0:
            m[i] = 0.0
            m[i + 1] = 0.0
        else:
            a = m[i] / deltas[i]
            b = m[i + 1] / deltas[i]
            s = a * a + b * b
            if s > 9.0:
                tau = 3.0 / (s ** 0.5)
                m[i] = tau * a * deltas[i]
                m[i + 1] = tau * b * deltas[i]

    cmds = [f"M {xs[0]:.1f} {ys[0]:.1f}"]
    for i in range(n - 1):
        dx = xs[i + 1] - xs[i]
        c1x = xs[i] + dx / 3.0
        c1y = ys[i] + m[i] * dx / 3.0
        c2x = xs[i + 1] - dx / 3.0
        c2y = ys[i + 1] - m[i + 1] * dx / 3.0
        cmds.append(f"C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {xs[i + 1]:.1f} {ys[i + 1]:.1f}")
    return " ".join(cmds)


def render_svg(metrics: dict[str, Any], theme: str, lang: str) -> str:
    is_dark = theme == "dark"
    is_pt = lang == "pt"

    fg = "#EDEDEA" if is_dark else "#181715"
    muted = "#8B949E" if is_dark else "#57606A"
    subtle = "#6E7681" if is_dark else "#6E7781"
    hairline = "rgba(237, 237, 234, 0.12)" if is_dark else "rgba(24, 23, 21, 0.12)"
    gridline = "rgba(237, 237, 234, 0.06)" if is_dark else "rgba(24, 23, 21, 0.06)"
    accent = "#FF6A3D" if is_dark else "#D94E24"
    fill_top = "0.28" if is_dark else "0.22"

    labels = {
        "title": "Estatísticas do GitHub — Felipe Madison" if is_pt else "GitHub Stats — Felipe Madison",
        "k1": "CONTRIBUIÇÕES · 12M" if is_pt else "CONTRIBUTIONS · 12M",
        "k2": "COMMITS · PRS (12M)",
        "k3": "ESTRELAS" if is_pt else "STARS",
        "k4": "SEQUÊNCIA" if is_pt else "STREAK",
        "peak": f"pico {metrics['longest_streak']}d" if is_pt else f"best {metrics['longest_streak']}d",
        "activity_left": "ATIVIDADE · ÚLTIMOS 30 DIAS" if is_pt else "ACTIVITY · LAST 30 DAYS",
        "activity_right": (
            f"{fmt_int(metrics['last_30_total'], 'pt')} contribuições · pico {metrics['last_30_peak']}/dia"
            if is_pt
            else f"{fmt_int(metrics['last_30_total'], 'en')} contributions · peak {metrics['last_30_peak']}/day"
        ),
        "other": "Outras" if is_pt else "Other",
        "updated": f"atualizado {metrics['date_pt']}" if is_pt else f"updated {metrics['date_en']}",
    }

    counts = metrics["last_30_counts"]
    max_c = max(counts) if counts else 1
    if max_c == 0:
        max_c = 1

    x0, x1 = 8.0, 872.0
    y_top, y_bottom = 108.0, 152.0
    step = (x1 - x0) / max(1, len(counts) - 1)
    points: list[tuple[float, float]] = []
    for i, c in enumerate(counts):
        x = x0 + i * step
        y = y_bottom - (c / max_c) * (y_bottom - y_top)
        points.append((x, y))

    line_d = build_smooth_path(points)
    area_d = f"{line_d} L {x1:.1f} {y_bottom:.1f} L {x0:.1f} {y_bottom:.1f} Z"
    end_x, end_y = points[-1]

    bar_x = 8.0
    bar_w = 864.0
    gap = 3.0
    langs = metrics["languages"]
    usable_w = bar_w - gap * max(0, len(langs) - 1)
    bar_rects: list[str] = []
    legend_items: list[str] = []

    cursor_x = bar_x
    legend_x = 8.0
    for item in langs:
        seg_w = max(6.0, usable_w * (item["pct"] / 100.0))
        if cursor_x + seg_w > bar_x + bar_w:
            seg_w = max(2.0, bar_x + bar_w - cursor_x)
        raw_name = labels["other"] if item["name"] == "__other__" else item["name"]
        name = escape(raw_name)
        pct_str = fmt_pct(item["pct"], lang)
        bar_rects.append(
            f'  <rect x="{cursor_x:.1f}" y="170" width="{seg_w:.1f}" height="6" rx="3" fill="{item["color"]}" />'
        )
        cursor_x += seg_w + gap

        legend_items.append(
            f'  <circle cx="{legend_x + 4:.1f}" cy="193" r="3.5" fill="{item["color"]}" />'
        )
        legend_items.append(
            f'  <text x="{legend_x + 13:.1f}" y="197" class="font-mono" font-size="11" fill="{fg}">{name} '
            f'<tspan fill="{muted}">{pct_str}</tspan></text>'
        )
        legend_x += 26 + (len(raw_name) + len(pct_str) + 1) * 6.8

    uid = f"{theme}-{lang}"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 212" width="880" height="212" role="img" aria-label="{escape(labels['title'])}">
  <title>{escape(labels['title'])}</title>
  <defs>
    <linearGradient id="sparkFill-{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{fill_top}" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0" />
    </linearGradient>
  </defs>

  <style>
    .font-sans {{
      font-family: 'Geist Variable', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      font-variant-numeric: tabular-nums;
    }}
    .font-mono {{
      font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-variant-numeric: tabular-nums;
    }}
    @keyframes drawSpark {{
      0% {{ stroke-dashoffset: 1100; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
    @keyframes fadeArea {{
      0%, 20% {{ opacity: 0; }}
      100% {{ opacity: 1; }}
    }}
    @keyframes pulseLive {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.35; transform: scale(0.72); }}
    }}
    .spark-line {{
      stroke-dasharray: 1100;
      stroke-dashoffset: 0;
      animation: drawSpark 1.6s cubic-bezier(0.16, 1, 0.3, 1) 1;
    }}
    .spark-area {{
      animation: fadeArea 1.8s ease-out 1;
    }}
    .live-ring {{
      transform-box: fill-box;
      transform-origin: center;
      animation: pulseLive 2.6s ease-in-out infinite;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .spark-line, .spark-area, .live-ring {{ animation: none !important; }}
      .spark-line {{ stroke-dashoffset: 0 !important; }}
    }}
  </style>

  <!-- Top hairline -->
  <line x1="8" y1="2" x2="872" y2="2" stroke="{hairline}" stroke-width="1" />

  <!-- Row 1: KPI Strip -->
  <text x="8" y="24" class="font-mono" font-size="9.5" fill="{muted}" letter-spacing="1.2">{escape(labels['k1'])}</text>
  <text x="8" y="56" class="font-sans" font-size="28" font-weight="600" fill="{fg}" letter-spacing="-0.8">{fmt_int(metrics['total_contributions'], lang)}</text>

  <line x1="224" y1="14" x2="224" y2="62" stroke="{hairline}" stroke-width="1" />
  <text x="242" y="24" class="font-mono" font-size="9.5" fill="{muted}" letter-spacing="1.2">{escape(labels['k2'])}</text>
  <text x="242" y="56" class="font-sans" font-size="28" font-weight="600" fill="{fg}" letter-spacing="-0.8">{fmt_int(metrics['commits'], lang)}<tspan class="font-mono" font-size="12" font-weight="500" fill="{muted}">  · {metrics['prs']} PRs</tspan></text>

  <line x1="486" y1="14" x2="486" y2="62" stroke="{hairline}" stroke-width="1" />
  <text x="504" y="24" class="font-mono" font-size="9.5" fill="{muted}" letter-spacing="1.2">{escape(labels['k3'])}</text>
  <text x="504" y="56" class="font-sans" font-size="28" font-weight="600" fill="{fg}" letter-spacing="-0.8">{fmt_int(metrics['stars'], lang)}</text>

  <line x1="654" y1="14" x2="654" y2="62" stroke="{hairline}" stroke-width="1" />
  <text x="672" y="24" class="font-mono" font-size="9.5" fill="{muted}" letter-spacing="1.2">{escape(labels['k4'])}</text>
  <text x="672" y="56" class="font-sans" font-size="28" font-weight="600" fill="{accent}" letter-spacing="-0.8">{metrics['current_streak']}d<tspan class="font-mono" font-size="12" font-weight="500" fill="{muted}">  · {escape(labels['peak'])}</tspan></text>

  <!-- Divider -->
  <line x1="8" y1="74" x2="872" y2="74" stroke="{hairline}" stroke-width="1" />

  <!-- Row 2: 30-day real activity wave -->
  <text x="8" y="94" class="font-mono" font-size="9.5" fill="{muted}" letter-spacing="1.2">{escape(labels['activity_left'])}</text>
  <text x="872" y="94" text-anchor="end" class="font-mono" font-size="10.5" fill="{muted}">{escape(labels['activity_right'])}</text>

  <line x1="8" y1="130" x2="872" y2="130" stroke="{gridline}" stroke-width="1" stroke-dasharray="3 4" />
  <line x1="8" y1="152" x2="872" y2="152" stroke="{hairline}" stroke-width="1" />

  <path class="spark-area" d="{area_d}" fill="url(#sparkFill-{uid})" />
  <path class="spark-line" d="{line_d}" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
  <circle class="live-ring" cx="{end_x:.1f}" cy="{end_y:.1f}" r="6" fill="{accent}" fill-opacity="0.28" />
  <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="3.2" fill="{accent}" />

  <!-- Row 3: Segmented language bar -->
{chr(10).join(bar_rects)}
{chr(10).join(legend_items)}
  <text x="872" y="197" text-anchor="end" class="font-mono" font-size="9.5" fill="{subtle}">{escape(labels['updated'])}</text>

  <!-- Bottom hairline -->
  <line x1="8" y1="210" x2="872" y2="210" stroke="{hairline}" stroke-width="1" />
</svg>
"""
    ET.fromstring(svg.encode("utf-8"))
    return svg


def main() -> None:
    token = get_token()
    user = fetch_github_data(LOGIN, token)
    metrics = compute_metrics(user)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("stats-dark.svg", "dark", "pt"),
        ("stats-light.svg", "light", "pt"),
        ("stats-en-dark.svg", "dark", "en"),
        ("stats-en-light.svg", "light", "en"),
    ]
    for filename, theme, lang in targets:
        svg = render_svg(metrics, theme=theme, lang=lang)
        (ASSETS_DIR / filename).write_text(svg, encoding="utf-8")

    print(
        f"Stats gerados e validados (XML ok): {metrics['total_contributions']} contribuições (12m), "
        f"{metrics['commits']} commits, {metrics['prs']} PRs, {metrics['stars']} estrelas, "
        f"sequência {metrics['current_streak']}d."
    )


if __name__ == "__main__":
    main()
