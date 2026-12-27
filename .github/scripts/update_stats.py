#!/usr/bin/env python3
"""Generate Obsidian Carbon x Warm Copper GitHub telemetry SVG cards.

Uses only the Python standard library so it runs fast inside GitHub Actions with
zero third-party dependencies or external stats servers.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import sys
import urllib.request
from pathlib import Path

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    following { totalCount }
    repositories(privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        pushedAt
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      restrictedContributionsCount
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
  }
}
"""

THEMES = {
    "dark": {
        "bg0": "#0B0C0E",
        "bg1": "#111216",
        "card": "#111215",
        "card_border": "#1C1E24",
        "outer_border": "#262830",
        "text": "#F4F4F5",
        "sub": "#A1A1AA",
        "muted": "#71717A",
        "accent0": "#E06C3A",
        "accent1": "#F4A273",
        "accent2": "#A1A1AA",
        "bar_bg": "#22242B",
        "grid_line": "#22242B",
        "spark_stroke": "#E06C3A",
        "spark_top": "#E06C3A",
        "spark_top_op": "0.28",
        "spark_bot": "#E06C3A",
        "spark_bot_op": "0.00",
        "dot_ring": "#111215",
        "lang_palette": ["#E06C3A", "#F4A273", "#D4D4D8", "#8A8D98", "#5A5E6A", "#3B3E47"],
    },
    "light": {
        "bg0": "#FFFFFF",
        "bg1": "#FAFAFB",
        "card": "#FFFFFF",
        "card_border": "#ECECEF",
        "outer_border": "#E4E4E7",
        "text": "#111215",
        "sub": "#52525B",
        "muted": "#71717A",
        "accent0": "#C25528",
        "accent1": "#9A3F1A",
        "accent2": "#52525B",
        "bar_bg": "#E4E4E7",
        "grid_line": "#E4E4E7",
        "spark_stroke": "#C25528",
        "spark_top": "#C25528",
        "spark_top_op": "0.20",
        "spark_bot": "#C25528",
        "spark_bot_op": "0.00",
        "dot_ring": "#FFFFFF",
        "lang_palette": ["#C25528", "#E08B5E", "#3F3F46", "#71717A", "#A1A1AA", "#D4D4D8"],
    },
}


def fetch_github_data(username: str, token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{username}-profile-stats",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    return data


def format_month_year(iso_date: str) -> str:
    return dt.date.fromisoformat(iso_date[:10]).strftime("%b %Y")


def format_short_date(iso_date: str) -> str:
    return dt.date.fromisoformat(iso_date[:10]).strftime("%b %d, %Y")


def compute_metrics(user: dict) -> dict:
    repos = user["repositories"]
    nodes = repos["nodes"]
    total_stars = sum(n.get("stargazerCount", 0) for n in nodes)

    lang_bytes: dict[str, int] = {}
    for repo in nodes:
        for edge in ((repo.get("languages") or {}).get("edges") or []):
            size = int(edge.get("size") or 0)
            name = (edge.get("node") or {}).get("name")
            if name and size > 0:
                lang_bytes[name] = lang_bytes.get(name, 0) + size

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]
    languages = [{"name": n, "bytes": sz, "pct": sz * 100.0 / total_bytes} for n, sz in top_langs]

    contrib = user["contributionsCollection"]
    calendar = contrib["contributionCalendar"]
    weekly_totals: list[tuple[str, int]] = []
    all_days: list[tuple[str, int]] = []
    for w in calendar["weeks"]:
        days = w["contributionDays"]
        if not days:
            continue
        weekly_totals.append((days[0]["date"], sum(int(d["contributionCount"]) for d in days)))
        for d in days:
            all_days.append((d["date"], int(d["contributionCount"])))

    active_days = sum(1 for _, c in all_days if c > 0)
    peak_date, peak_count = max(all_days, key=lambda x: x[1]) if all_days else ("", 0)

    longest_streak = 0
    current = 0
    for _, c in all_days:
        if c > 0:
            current += 1
            longest_streak = max(longest_streak, current)
        else:
            current = 0

    return {
        "created_at": user["createdAt"],
        "followers": int(user["followers"]["totalCount"]),
        "repo_count": int(repos["totalCount"]),
        "total_stars": int(total_stars),
        "total_contrib": int(calendar["totalContributions"]),
        "commits": int(contrib["totalCommitContributions"]),
        "prs": int(contrib["totalPullRequestContributions"]),
        "new_repos": int(contrib["totalRepositoryContributions"]),
        "active_days": active_days,
        "peak_date": peak_date,
        "peak_count": peak_count,
        "longest_streak": longest_streak,
        "languages": languages,
        "weekly": weekly_totals,
    }


def build_sparkline_paths(weekly: list[tuple[str, int]], x0: float, y0: float, w: float, h: float) -> tuple[str, str, float, float, int]:
    if not weekly:
        return "", "", x0, y0 + h, 0
    counts = [c for _, c in weekly]
    max_val = max(max(counts), 1)
    n = len(weekly)
    step = w / max(n - 1, 1)
    pts = [(x0 + i * step, y0 + h - (c / max_val) * (h - 6)) for i, c in enumerate(counts)]

    parts = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(1, len(pts)):
        xp, yp = pts[i - 1]
        xc, yc = pts[i]
        xm = (xp + xc) / 2.0
        parts.append(f"C {xm:.1f} {yp:.1f}, {xm:.1f} {yc:.1f}, {xc:.1f} {yc:.1f}")
    line_d = " ".join(parts)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {y0 + h:.1f} L {pts[0][0]:.1f} {y0 + h:.1f} Z"
    peak_i = max(range(n), key=lambda i: counts[i])
    return line_d, area_d, pts[peak_i][0], pts[peak_i][1], counts[peak_i]


def render_svg(username: str, metrics: dict, theme_name: str, synced_label: str) -> str:
    t = THEMES[theme_name]
    gid = f"ob{theme_name[0]}"
    palette = t["lang_palette"]
    esc_user = html.escape(username)

    since_str = format_month_year(metrics["created_at"])
    peak_sub = f"on {format_short_date(metrics['peak_date'])}" if metrics["peak_date"] else "no data yet"
    commit_sub = f"{metrics['commits']} commits · {metrics['new_repos']} new repos"
    repo_sub = f"{metrics['total_stars']} stars · {metrics['followers']} followers"
    streak_sub = f"{metrics['active_days']} active days · since {since_str}"

    kpis = [
        ("CONTRIBUTIONS (1Y)", str(metrics["total_contrib"]), commit_sub, t["accent0"]),
        ("PUBLIC REPOS", str(metrics["repo_count"]), repo_sub, t["accent1"]),
        ("PEAK DAY", str(metrics["peak_count"]), peak_sub, t["accent0"]),
        ("LONGEST STREAK", f"{metrics['longest_streak']}d", streak_sub, t["accent2"]),
    ]

    kpi_svg = []
    for i, (label, val, sub, color) in enumerate(kpis):
        cx = 44 + i * (266 + 16)
        kpi_svg.append(
            f'<rect x="{cx}" y="62" width="266" height="82" rx="11" fill="{t["card"]}" stroke="{t["card_border"]}" stroke-width="1"/>'
            f'<rect x="{cx + 18}" y="62" width="34" height="2" rx="1" fill="{color}"/>'
            f'<text class="mono" x="{cx + 18}" y="86" font-size="9.6" font-weight="600" fill="{t["muted"]}" letter-spacing="0.55">{html.escape(label)}</text>'
            f'<text class="sans" x="{cx + 18}" y="117" font-size="27" font-weight="700" fill="{t["text"]}" letter-spacing="-0.8">{html.escape(val)}</text>'
            f'<text class="mono" x="{cx + 18}" y="134" font-size="10.2" fill="{t["sub"]}">{html.escape(sub)}</text>'
        )

    bar_x, bar_y, bar_w, bar_h = 66, 194, 504, 9
    langs = metrics["languages"]
    total_pct = sum(l["pct"] for l in langs) or 1.0
    bar_segments = []
    cursor_x = float(bar_x)
    for idx, lang in enumerate(langs):
        seg_w = (lang["pct"] / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = (bar_x + bar_w) - cursor_x
        bar_segments.append(
            f'<rect x="{cursor_x:.2f}" y="{bar_y}" width="{max(seg_w, 0.5):.2f}" height="{bar_h}" fill="{palette[idx % len(palette)]}"/>'
        )
        cursor_x += seg_w

    legend_svg = []
    for idx, lang in enumerate(langs):
        col, row = idx % 3, idx // 3
        lx = 66 + col * 174
        ly = 227 + row * 21
        name_display = "Jupyter" if lang["name"] == "Jupyter Notebook" else lang["name"]
        legend_svg.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.6" fill="{palette[idx % len(palette)]}"/>'
            f'<text class="sans" x="{lx + 14}" y="{ly}" font-size="11.2" font-weight="500" fill="{t["text"]}">{html.escape(name_display)}</text>'
            f'<text class="mono" x="{lx + 154}" y="{ly}" font-size="10.4" fill="{t["muted"]}" text-anchor="end">{lang["pct"]:.1f}%</text>'
        )

    weekly = metrics["weekly"]
    sx, sy, sw, sh = 630, 192, 504, 46
    line_d, area_d, px, py, peak_wk_val = build_sparkline_paths(weekly, sx, sy, sw, sh)
    start_lbl = format_month_year(weekly[0][0]) if weekly else ""
    end_lbl = format_month_year(weekly[-1][0]) if weekly else ""
    wk_peak_lbl = f"peak week: {peak_wk_val}" if peak_wk_val else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="292" viewBox="0 0 1200 292" role="img" aria-label="GitHub Activity for {esc_user}">
  <defs>
    <linearGradient id="sBg{gid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <linearGradient id="sArea{gid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['spark_top']}" stop-opacity="{t['spark_top_op']}"/>
      <stop offset="100%" stop-color="{t['spark_bot']}" stop-opacity="{t['spark_bot_op']}"/>
    </linearGradient>
    <clipPath id="sClip{gid}"><rect x="12" y="10" width="1176" height="272" rx="14"/></clipPath>
    <clipPath id="langClip{gid}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5"/></clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Inter", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, "SFMono-Regular", Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    </style>
  </defs>

  <g clip-path="url(#sClip{gid})">
    <rect x="12" y="10" width="1176" height="272" fill="url(#sBg{gid})"/>
  </g>
  <rect x="12" y="10" width="1176" height="272" rx="14" fill="none" stroke="{t['outer_border']}" stroke-width="1"/>

  <text class="mono" x="44" y="40" font-size="10.4" font-weight="600" fill="{t['text']}" letter-spacing="0.85">GITHUB ACTIVITY</text>
  <text class="mono" x="172" y="40" font-size="10.4" fill="{t['muted']}">·  @{esc_user}</text>
  <text class="mono" x="1156" y="40" font-size="10.2" fill="{t['muted']}" text-anchor="end">synced {html.escape(synced_label)}</text>

  {"".join(kpi_svg)}

  <rect x="44" y="160" width="548" height="102" rx="11" fill="{t['card']}" stroke="{t['card_border']}" stroke-width="1"/>
  <text class="mono" x="66" y="181" font-size="9.6" font-weight="600" fill="{t['muted']}" letter-spacing="0.65">TOP LANGUAGES</text>
  <text class="mono" x="570" y="181" font-size="9.6" fill="{t['muted']}" text-anchor="end">by repository bytes</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5" fill="{t['bar_bg']}"/>
  <g clip-path="url(#langClip{gid})">{"".join(bar_segments)}</g>
  {"".join(legend_svg)}

  <rect x="608" y="160" width="548" height="102" rx="11" fill="{t['card']}" stroke="{t['card_border']}" stroke-width="1"/>
  <text class="mono" x="630" y="181" font-size="9.6" font-weight="600" fill="{t['muted']}" letter-spacing="0.65">52-WEEK CONTRIBUTION CURVE</text>
  <text class="mono" x="1134" y="181" font-size="9.6" font-weight="600" fill="{t['accent0']}" text-anchor="end">{html.escape(wk_peak_lbl)}</text>
  <line x1="{sx}" y1="{sy + 6}" x2="{sx + sw}" y2="{sy + 6}" stroke="{t['grid_line']}" stroke-width="0.9" stroke-dasharray="3 4"/>
  <line x1="{sx}" y1="{sy + sh / 2 + 3}" x2="{sx + sw}" y2="{sy + sh / 2 + 3}" stroke="{t['grid_line']}" stroke-width="0.9" stroke-dasharray="3 4"/>
  <line x1="{sx}" y1="{sy + sh}" x2="{sx + sw}" y2="{sy + sh}" stroke="{t['grid_line']}" stroke-width="1"/>
  <path d="{area_d}" fill="url(#sArea{gid})"/>
  <path d="{line_d}" fill="none" stroke="{t['spark_stroke']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="{t['spark_stroke']}" stroke="{t['dot_ring']}" stroke-width="2"/>
  <text class="mono" x="{sx}" y="252" font-size="9.6" fill="{t['muted']}">{html.escape(start_lbl)}</text>
  <text class="mono" x="{sx + sw}" y="252" font-size="9.6" fill="{t['muted']}" text-anchor="end">{html.escape(end_lbl)}</text>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render GitHub telemetry SVG cards.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "Sumit95233")
    parser.add_argument("--input-json", help="Read GraphQL JSON response from a local file.")
    parser.add_argument("--output-dir", default="assets", help="Output directory.")
    args = parser.parse_args()

    if args.input_json:
        raw_text = Path(args.input_json).read_text(encoding="utf-8")
        data = json.loads(raw_text[raw_text.find("{"):])
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise RuntimeError("Missing GITHUB_TOKEN environment variable.")
        data = fetch_github_data(args.username, token)

    metrics = compute_metrics(data["data"]["user"])
    synced_label = dt.datetime.now(dt.timezone.utc).strftime("%b %d, %Y UTC")
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for theme_name in ("dark", "light"):
        (out_dir / f"stats-{theme_name}.svg").write_text(render_svg(args.username, metrics, theme_name, synced_label), encoding="utf-8", newline="\n")
    print(f"Generated stats cards for @{args.username}: {metrics['total_contrib']} contrib, {metrics['repo_count']} repos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
