#!/usr/bin/env python3
"""Generate Blood-Obsidian / Crimson Ivory GitHub telemetry SVG cards.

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
        "bg0": "#060103",
        "bg1": "#130307",
        "card": "#0E0306",
        "card_border": "#2E0B14",
        "outer_border": "#3B111C",
        "text": "#FFF4F5",
        "sub": "#C8A4AB",
        "muted": "#8A626A",
        "accent0": "#FF1744",
        "accent1": "#FF6B35",
        "accent2": "#DC143C",
        "bar_bg": "#24080F",
        "grid_line": "#350C16",
        "spark_stroke": "#FF1744",
        "spark_top": "#FF1744",
        "spark_top_op": "0.42",
        "spark_bot": "#880E24",
        "spark_bot_op": "0.02",
        "dot_ring": "#0E0306",
        "lang_palette": ["#FF1744", "#FF6B35", "#DC143C", "#FB7185", "#9F1239", "#6B1224"],
    },
    "light": {
        "bg0": "#FFF8F9",
        "bg1": "#FFF1F3",
        "card": "#FFFFFF",
        "card_border": "#F0C8D0",
        "outer_border": "#E6B4BF",
        "text": "#1A050A",
        "sub": "#5C2F39",
        "muted": "#8C5B66",
        "accent0": "#C8102E",
        "accent1": "#C2410C",
        "accent2": "#9F1239",
        "bar_bg": "#F2D5DC",
        "grid_line": "#F0C8D0",
        "spark_stroke": "#C8102E",
        "spark_top": "#C8102E",
        "spark_top_op": "0.26",
        "spark_bot": "#9F1239",
        "spark_bot_op": "0.02",
        "dot_ring": "#FFFFFF",
        "lang_palette": ["#C8102E", "#C2410C", "#9F1239", "#E11D48", "#7F0D22", "#B45309"],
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
    d = dt.date.fromisoformat(iso_date[:10])
    return d.strftime("%b %Y")


def format_short_date(iso_date: str) -> str:
    d = dt.date.fromisoformat(iso_date[:10])
    return d.strftime("%b %d, %Y")


def compute_metrics(user: dict) -> dict:
    repos = user["repositories"]
    repo_count = repos["totalCount"]
    nodes = repos["nodes"]
    total_stars = sum(n.get("stargazerCount", 0) for n in nodes)

    lang_bytes: dict[str, int] = {}
    for repo in nodes:
        edges = (repo.get("languages") or {}).get("edges") or []
        for edge in edges:
            size = int(edge.get("size") or 0)
            node = edge.get("node") or {}
            name = node.get("name")
            if not name or size <= 0:
                continue
            lang_bytes[name] = lang_bytes.get(name, 0) + size

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]
    languages = [
        {"name": name, "bytes": size, "pct": size * 100.0 / total_bytes}
        for name, size in top_langs
    ]

    contrib = user["contributionsCollection"]
    calendar = contrib["contributionCalendar"]
    total_contrib = int(calendar["totalContributions"])
    commits = int(contrib["totalCommitContributions"])
    prs = int(contrib["totalPullRequestContributions"])
    new_repos = int(contrib["totalRepositoryContributions"])

    weeks = calendar["weeks"]
    weekly_totals: list[tuple[str, int]] = []
    all_days: list[tuple[str, int]] = []
    for w in weeks:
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
            if current > longest_streak:
                longest_streak = current
        else:
            current = 0

    return {
        "created_at": user["createdAt"],
        "followers": int(user["followers"]["totalCount"]),
        "repo_count": int(repo_count),
        "total_stars": int(total_stars),
        "total_contrib": total_contrib,
        "commits": commits,
        "prs": prs,
        "new_repos": new_repos,
        "active_days": active_days,
        "peak_date": peak_date,
        "peak_count": peak_count,
        "longest_streak": longest_streak,
        "languages": languages,
        "weekly": weekly_totals,
    }


def build_sparkline_paths(weekly: list[tuple[str, int]], x0: float, y0: float, w: float, h: float) -> tuple[str, str, float, float, int, str]:
    if not weekly:
        return "", "", x0, y0 + h, 0, ""
    counts = [c for _, c in weekly]
    max_val = max(max(counts), 1)
    n = len(weekly)
    step = w / max(n - 1, 1)

    pts: list[tuple[float, float]] = []
    for i, c in enumerate(counts):
        px = x0 + i * step
        py = y0 + h - (c / max_val) * (h - 6)
        pts.append((px, py))

    line_parts = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(1, len(pts)):
        x_prev, y_prev = pts[i - 1]
        x_curr, y_curr = pts[i]
        xm = (x_prev + x_curr) / 2.0
        line_parts.append(f"C {xm:.1f} {y_prev:.1f}, {xm:.1f} {y_curr:.1f}, {x_curr:.1f} {y_curr:.1f}")
    line_d = " ".join(line_parts)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {y0 + h:.1f} L {pts[0][0]:.1f} {y0 + h:.1f} Z"

    peak_i = max(range(n), key=lambda i: counts[i])
    return line_d, area_d, pts[peak_i][0], pts[peak_i][1], counts[peak_i], weekly[peak_i][0]


def render_svg(username: str, metrics: dict, theme_name: str, synced_label: str) -> str:
    t = THEMES[theme_name]
    gid = f"{theme_name[0]}"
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
        ("PEAK DAY", str(metrics["peak_count"]), peak_sub, t["accent2"]),
        ("LONGEST STREAK", f"{metrics['longest_streak']}d", streak_sub, t["accent0"]),
    ]

    kpi_svg = []
    for i, (label, val, sub, color) in enumerate(kpis):
        cx = 44 + i * (266 + 16)
        kpi_svg.append(
            f'<rect x="{cx}" y="66" width="266" height="82" rx="12" fill="{t["card"]}" stroke="{t["card_border"]}" stroke-width="1"/>'
            f'<rect x="{cx + 18}" y="66" width="46" height="2.6" rx="1.3" fill="{color}" opacity="0.95"/>'
            f'<text class="mono" x="{cx + 18}" y="90" font-size="10.2" font-weight="700" fill="{t["muted"]}" letter-spacing="0.6">{html.escape(label)}</text>'
            f'<text class="sans" x="{cx + 18}" y="120" font-size="27.5" font-weight="800" fill="{t["text"]}" letter-spacing="-0.6">{html.escape(val)}</text>'
            f'<text class="mono" x="{cx + 18}" y="137" font-size="10.5" fill="{t["sub"]}">{html.escape(sub)}</text>'
        )

    bar_x, bar_y, bar_w, bar_h = 66, 198, 504, 10
    langs = metrics["languages"]
    bar_clip_id = f"langBarClip{gid}"
    bar_segments = []
    cursor_x = float(bar_x)
    total_pct = sum(l["pct"] for l in langs) or 1.0
    for idx, lang in enumerate(langs):
        seg_w = (lang["pct"] / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = (bar_x + bar_w) - cursor_x
        color = palette[idx % len(palette)]
        bar_segments.append(
            f'<rect x="{cursor_x:.2f}" y="{bar_y}" width="{max(seg_w, 0.5):.2f}" height="{bar_h}" fill="{color}"/>'
        )
        cursor_x += seg_w

    legend_svg = []
    for idx, lang in enumerate(langs):
        col = idx % 3
        row = idx // 3
        lx = 66 + col * 174
        ly = 231 + row * 21
        color = palette[idx % len(palette)]
        name_display = "Jupyter" if lang["name"] == "Jupyter Notebook" else lang["name"]
        pct_text = f"{lang['pct']:.1f}%"
        legend_svg.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.8" fill="{color}"/>'
            f'<text class="sans" x="{lx + 14}" y="{ly}" font-size="11.5" font-weight="600" fill="{t["text"]}">{html.escape(name_display)}</text>'
            f'<text class="mono" x="{lx + 154}" y="{ly}" font-size="10.8" fill="{t["muted"]}" text-anchor="end">{pct_text}</text>'
        )

    weekly = metrics["weekly"]
    sx, sy, sw, sh = 630, 195, 504, 46
    line_d, area_d, px, py, peak_wk_val, _ = build_sparkline_paths(weekly, sx, sy, sw, sh)
    start_lbl = format_month_year(weekly[0][0]) if weekly else ""
    end_lbl = format_month_year(weekly[-1][0]) if weekly else ""
    wk_peak_lbl = f"peak week: {peak_wk_val}" if peak_wk_val else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="296" viewBox="0 0 1200 296" role="img" aria-label="GitHub Telemetry for {esc_user}">
  <defs>
    <linearGradient id="sBg{gid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <linearGradient id="sAccent{gid}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#880E24"/>
      <stop offset="38%" stop-color="{t['accent0']}"/>
      <stop offset="72%" stop-color="{t['accent1']}"/>
      <stop offset="100%" stop-color="{t['accent2']}"/>
    </linearGradient>
    <linearGradient id="sparkArea{gid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['spark_top']}" stop-opacity="{t['spark_top_op']}"/>
      <stop offset="100%" stop-color="{t['spark_bot']}" stop-opacity="{t['spark_bot_op']}"/>
    </linearGradient>
    <radialGradient id="sGlow{gid}" cx="85%" cy="8%" r="48%">
      <stop offset="0%" stop-color="{t['accent0']}" stop-opacity="{'0.16' if theme_name == 'dark' else '0.08'}"/>
      <stop offset="100%" stop-color="{t['accent0']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="sClip{gid}">
      <rect x="12" y="10" width="1176" height="276" rx="18"/>
    </clipPath>
    <clipPath id="{bar_clip_id}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Inter", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, "SFMono-Regular", Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
      .pk {{ animation: pkPulse{gid} 1.8s ease-in-out infinite; }}
      @keyframes pkPulse{gid} {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    </style>
  </defs>

  <g clip-path="url(#sClip{gid})">
    <rect x="12" y="10" width="1176" height="276" fill="url(#sBg{gid})"/>
    <rect x="12" y="10" width="1176" height="276" fill="url(#sGlow{gid})"/>
    <rect x="12" y="10" width="1176" height="3" fill="url(#sAccent{gid})"/>
  </g>
  <rect x="12" y="10" width="1176" height="276" rx="18" fill="none" stroke="{t['outer_border']}" stroke-width="1.2"/>

  <!-- Header -->
  <circle class="pk" cx="50" cy="40" r="3.8" fill="{t['accent0']}"/>
  <text class="mono" x="62" y="44" font-size="11.2" font-weight="800" fill="{t['text']}" letter-spacing="0.9">GITHUB TELEMETRY</text>
  <text class="mono" x="200" y="44" font-size="11.2" fill="{t['muted']}">·  @{esc_user}</text>
  <text class="mono" x="1156" y="44" font-size="10.8" fill="{t['muted']}" text-anchor="end">auto-synced {html.escape(synced_label)}</text>

  <!-- 4 KPI Bento Cards -->
  {"".join(kpi_svg)}

  <!-- Bottom Split Left: Languages -->
  <rect x="44" y="164" width="548" height="102" rx="12" fill="{t['card']}" stroke="{t['card_border']}" stroke-width="1"/>
  <text class="mono" x="66" y="185" font-size="10.2" font-weight="700" fill="{t['muted']}" letter-spacing="0.7">TOP LANGUAGES</text>
  <text class="mono" x="570" y="185" font-size="10.2" fill="{t['sub']}" text-anchor="end">by repository bytes</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{t['bar_bg']}"/>
  <g clip-path="url(#{bar_clip_id})">
    {"".join(bar_segments)}
  </g>
  {"".join(legend_svg)}

  <!-- Bottom Split Right: 52-Week Activity Sparkline -->
  <rect x="608" y="164" width="548" height="102" rx="12" fill="{t['card']}" stroke="{t['card_border']}" stroke-width="1"/>
  <text class="mono" x="630" y="185" font-size="10.2" font-weight="700" fill="{t['muted']}" letter-spacing="0.7">52-WEEK CONTRIBUTION CURVE</text>
  <text class="mono" x="1134" y="185" font-size="10.2" font-weight="700" fill="{t['accent0']}" text-anchor="end">{html.escape(wk_peak_lbl)}</text>
  <line x1="{sx}" y1="{sy + 6}" x2="{sx + sw}" y2="{sy + 6}" stroke="{t['grid_line']}" stroke-width="0.9" stroke-dasharray="3 4" opacity="0.8"/>
  <line x1="{sx}" y1="{sy + sh / 2 + 3}" x2="{sx + sw}" y2="{sy + sh / 2 + 3}" stroke="{t['grid_line']}" stroke-width="0.9" stroke-dasharray="3 4" opacity="0.8"/>
  <line x1="{sx}" y1="{sy + sh}" x2="{sx + sw}" y2="{sy + sh}" stroke="{t['grid_line']}" stroke-width="1"/>
  <path d="{area_d}" fill="url(#sparkArea{gid})"/>
  <path d="{line_d}" fill="none" stroke="{t['spark_stroke']}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle class="pk" cx="{px:.1f}" cy="{py:.1f}" r="7.5" fill="{t['spark_stroke']}" opacity="0.22"/>
  <circle cx="{px:.1f}" cy="{py:.1f}" r="4.2" fill="{t['spark_stroke']}" stroke="{t['dot_ring']}" stroke-width="2"/>
  <text class="mono" x="{sx}" y="255" font-size="10" fill="{t['muted']}">{html.escape(start_lbl)}</text>
  <text class="mono" x="{sx + sw}" y="255" font-size="10" fill="{t['muted']}" text-anchor="end">{html.escape(end_lbl)}</text>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render GitHub telemetry SVG cards.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "Sumit95233")
    parser.add_argument("--input-json", help="Read GraphQL JSON response from a local file instead of calling GitHub API.")
    parser.add_argument("--output-dir", default="assets", help="Directory where stats-dark.svg and stats-light.svg are written.")
    args = parser.parse_args()

    if args.input_json:
        raw_text = Path(args.input_json).read_text(encoding="utf-8")
        brace_idx = raw_text.find("{")
        if brace_idx == -1:
            raise ValueError("No JSON object found in input file.")
        data = json.loads(raw_text[brace_idx:])
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise RuntimeError("Missing GITHUB_TOKEN environment variable.")
        data = fetch_github_data(args.username, token)

    user = data["data"]["user"]
    metrics = compute_metrics(user)
    synced_label = dt.datetime.now(dt.timezone.utc).strftime("%b %d, %Y UTC")

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for theme_name in ("dark", "light"):
        svg = render_svg(args.username, metrics, theme_name, synced_label)
        (out_dir / f"stats-{theme_name}.svg").write_text(svg, encoding="utf-8", newline="\n")

    print(f"Generated stats cards for @{args.username}: {metrics['total_contrib']} contrib, {metrics['repo_count']} repos, peak {metrics['peak_count']}, streak {metrics['longest_streak']}d")
    return 0


if __name__ == "__main__":
    sys.exit(main())
