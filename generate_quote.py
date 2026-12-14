#!/usr/bin/env python3
"""Generate an animated dark-terminal cowsay SVG for a GitHub profile README."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import html
from pathlib import Path
import random
import textwrap

SVG_NS = "http://www.w3.org/2000/svg"


@dataclass(frozen=True)
class Theme:
    key: str
    label: str
    accent: str
    border: str
    pill_bg: str


THEMES: dict[str, Theme] = {
    "strategy": Theme(
        key="strategy",
        label="strategy",
        accent="#58a6ff",
        border="#388bfd",
        pill_bg="#12263f",
    ),
    "wit": Theme(
        key="wit",
        label="dev-wit",
        accent="#3fb950",
        border="#2ea043",
        pill_bg="#112b1c",
    ),
    "systems": Theme(
        key="systems",
        label="systems",
        accent="#d2a8ff",
        border="#a371f7",
        pill_bg="#25193a",
    ),
    "startup": Theme(
        key="startup",
        label="leverage",
        accent="#f0b429",
        border="#d29922",
        pill_bg="#33260f",
    ),
}

QUOTES_BY_CATEGORY: dict[str, list[str]] = {
    "strategy": [
        "There is no place like 127.0.0.1.",
        "Focus: CS x Business Strategy.",
        "Turning caffeine & edge cases into ROI.",
        "Strategy without execution is just a slide deck.",
        "Building scalable systems & defensible moats.",
        "Code is a liability; solving the right problem is the asset.",
        "Optimizing latency in code and friction in strategy.",
        "First make it work, then make it scale, then make it profitable.",
        "Data beats opinions—unless the data pipeline is broken.",
        "Translating 'can we add AI to this?' into actual architecture.",
        "Great engineering builds the engine; great strategy picks the road.",
        "Ship fast, measure real user behavior, kill vanity metrics.",
        "Technical debt is just venture debt paid in developer hours.",
        "The best code is the code you didn't need to write.",
        "Product-market fit fixes almost everything; architecture fixes the rest.",
        "A roadmap without trade-offs is just a wish list.",
        "Think in systems, validate with customers, execute in sprints.",
        "Automate the predictable so humans can solve the ambiguous.",
        "Simplicity scales; complexity compounds.",
        "Your architecture is a mirror of your business priorities.",
    ],
    "wit": [
        "My code works; I have no idea why. Ship it.",
        "99 little bugs in the code... take one down, 127 bugs left.",
        "Automating myself out of repetitive meetings.",
        "Works on my machine—let's containerize my machine.",
        "In theory, theory and practice are the same. In prod, they aren't.",
        "Debugging is being the detective in a crime you committed.",
        "Weeks of coding can save you hours of planning.",
        "It's not a bug; it's an undocumented enterprise feature.",
        "A SQL query walks into a bar, sees two tables, and asks: 'Can I join you?'",
        "There are 10 types of people: those who understand binary and those who don't.",
        "Premature optimization is the root of all evil.",
        "Always code as if the person maintaining your code is a violent psychopath.",
        "Documentation is a love letter you write to your future self.",
        "Cache invalidation, naming things, and off-by-one errors.",
        "Git commit -m 'fixed it for real this time'.",
        "I don't always test my code, but when I do, I do it in production.",
        "Software is eating the world—make sure it doesn't choke on edge cases.",
        "One does not simply deploy on a Friday afternoon.",
        "Hardware eventually fails; software eventually works.",
        "To understand recursion, one must first understand recursion.",
    ],
    "systems": [
        "Simplicity is prerequisite for reliability. — Edsger Dijkstra",
        "Talk is cheap. Show me the code. — Linus Torvalds",
        "Programs must be written for people to read. — Harold Abelson",
        "Make it work, make it right, make it fast. — Kent Beck",
        "First, solve the problem. Then, write the code. — John Johnson",
        "Controlling complexity is the essence of computer programming.",
        "Any fool can write code a computer understands; pros write for humans.",
        "The most dangerous phrase is: 'We've always done it this way.'",
        "Move fast with stable infrastructure.",
        "Measure twice, cut once, monitor continuously.",
    ],
    "startup": [
        "Build things people want, then build systems that scale them.",
        "Distribution and engineering are two halves of the same flywheel.",
        "Execution speed is a startup's sharpest competitive moat.",
        "Fall in love with the customer's problem, not your tech stack.",
        "Leverage comes from code, capital, and clear thinking.",
        "Small focused teams beat bloated committees every time.",
        "If everything is P0, nothing is P0.",
        "Clarity of thought precedes clarity of code.",
        "Good strategy says 'no' to ten good ideas to fund one great one.",
        "Feedback loops win championships—in ML models and in business.",
        "Don't mistake motion for progress or features for value.",
        "Every API is a contract; every product is a promise.",
        "Low latency isn't just a metric—it's a user experience feature.",
        "A prototype is worth a thousand pitch-deck slides.",
        "Compound interest applies to code quality just like capital.",
        "Solve for the bottleneck, ignore the noise.",
        "Strong opinions, weakly held, backed by telemetry.",
        "Great founders bridge the gap between zero-to-one and one-to-N.",
        "Elegance is when the design and the business model align.",
        "Stay curious, ship relentlessly, keep learning.",
    ],
}

DOODLES: list[str] = [
    # 1. Tux (Linux Penguin)
    r"""       \
        \   .--.
           |o_o |
           |:_/ |
          //   \ \
         (|     | )
        /\_   _/\
        \___)=(___/""",

    # 2. Classic Cowsay
    r"""       \   ^__^
        \  (oo)\_______
           (__)\       )\/\
               ||----w |
               ||     ||""",

    # 3. Rubber Duck Debugger
    r"""       \
        \    __
         \ <(o )___
            ( ._> /
             `---'""",

    # 4. Strategic Chess Knight
    r"""       \
        \   (\=,
         \  //  .\
           (( \_  \
            ))  `\_)
           (/     \
            |_____|""",

    # 5. Zen Bonsai Tree
    r"""       \
        \    ,.,
         \  (   )
           (  Y  )
            \ | /
           __|_|__
          |_______|""",

    # 6. Espresso & Terminal
    r"""       \
        \    ( (
         \    ) )
           .______.
           |      |]
           \      /
            `----'""",

    # 7. Curious Cat
    r"""       \
        \    /\_/\
         \  ( o.o )
             > ^ <""",

    # 8. Wise Owl
    r"""       \
        \   ,_,
         \ (O,O)
           (   )
           -"-"-""",

    # 9. Rocket Launch
    r"""       \
        \     ^
         \   / \
            |---|
            |   |
           /_____\
            v v v""",

    # 10. Friendly Bot
    r"""       \
        \   [o_o]
         \  /|__|\
             d  b""",

    # 11. Hacker Fox
    r"""       \
        \  /\   /\
         \ \ \_/ /
           ( o.o )
            > ^ <""",

    # 12. Server Rack
    r"""       \
        \  .-------.
         \ |[o] ===|
           |[o] ===|
           |[o] ===|
           '-------'""",

    # 13. Astronaut Helmet
    r"""       \
        \    .---.
         \  /     \
           | (o_o) |
            \     /
             '---'""",

    # 14. Strategy Pawn
    r"""       \
        \    (_)
         \   ) (
            (   )
           /_____\ """,

    # 15. Wizard Hat
    r"""       \
        \     /\
         \   /  \
            / *  \
          _/______\_ """,

    # 16. Snail (Slow Network)
    r"""       \
        \    .----.   @   @
         \  / .-"-.`.  \v/
            | | '\ \ \_/ )
          ,-\ `-.' /.'  /
         '---`----'----'""",

    # 17. Ghost in the Machine
    r"""       \
        \   .-.
         \ (o o)
           | O \
            \   \
             `~~~'""",

    # 18. Turtle (Steady Progress)
    r"""       \
        \    _____     ____
         \  /     \   |  o |
           |       |__| ___|
           |_______|___/
            |_| |_|""",

    # 19. Trophy / Milestone
    r"""       \
        \  .-------.
         \ |  #1   |
            \     /
             `---'
             _|_|_""",

    # 20. Binary Tree
    r"""       \
        \     (0)
         \   /   \
           (1)   (1)
           / \   / \
          0   1 0   1""",

    # 21. Retro Floppy Disk
    r"""       \
        \  .-------.
         \ | [===] |
           |       |
           | .---. |
           '-'---'-'""",

    # 22. Lightbulb Moment
    r"""       \
        \    .-.
         \  (   )
             '-'
             |=|""",

    # 23. Koala
    r"""       \
        \  {'v'}
         \ /(   )\
            ^   ^""",

    # 24. Laptop Workstation
    r"""       \
        \  .--------.
         \ | >_     |
           |________|
          /::::::::::\
          `----------'""",

    # 25. Octopus (Multi-threading)
    r"""       \
        \    .---.
         \  ( o o )
            /`-'-'\
           /| | | |\
          (_|_|_|_|_)""",
]


@dataclass(frozen=True)
class StyledLine:
    """A single terminal line with optional syntax-colored segments."""

    segments: tuple[tuple[str, str], ...]  # (text, css_class)

    @property
    def plain_text(self) -> str:
        return "".join(text for text, _ in self.segments)

    def __len__(self) -> int:
        return len(self.plain_text)


@dataclass(frozen=True)
class Scene:
    theme: Theme
    lines: list[StyledLine]


@dataclass(frozen=True)
class Config:
    num_scenes: int = 12
    scene_duration: float = 16.0
    fade_duration: float = 0.2
    type_sec_per_char: float = 0.017
    delete_sec_per_char: float = 0.008
    max_quote_width: int = 56
    font_size: int = 14
    line_height: int = 20
    char_width: float = 8.6
    pad_x: int = 32
    header_height: int = 40
    prompt_height: int = 28
    footer_height: int = 28
    card_width: int = 680
    title: str = "farid@strategy: ~/motd"


def build_cowsay(quote: str, doodle: str, theme: Theme, max_width: int) -> list[StyledLine]:
    body, author = (quote.split(" — ", 1) + [""])[:2]
    wrapped_body = textwrap.wrap(body.strip(), width=max_width) or [body.strip()]

    content_rows: list[tuple[str, bool]] = [(line, False) for line in wrapped_body]
    if author:
        content_rows.append((f"— {author.strip()}", True))

    inner_width = max(len(text) for text, _ in content_rows)
    border_cls = f"border-{theme.key}"
    doodle_cls = f"doodle-{theme.key}"
    author_cls = f"author-{theme.key}"

    lines: list[StyledLine] = [
        StyledLine((("  " + "_" * (inner_width + 2), border_cls),)),
    ]

    total = len(content_rows)
    for idx, (text, is_author) in enumerate(content_rows):
        if total == 1:
            left_delim, right_delim = " < ", " >"
        elif idx == 0:
            left_delim, right_delim = " / ", " \\"
        elif idx == total - 1:
            left_delim, right_delim = " \\ ", " /"
        else:
            left_delim, right_delim = " | ", " |"

        padded = text.rjust(inner_width) if is_author else text.ljust(inner_width)
        text_cls = author_cls if is_author else "quote-text"
        lines.append(
            StyledLine(
                (
                    (left_delim, border_cls),
                    (padded, text_cls),
                    (right_delim, border_cls),
                )
            )
        )

    lines.append(StyledLine((("  " + "-" * (inner_width + 2), border_cls),)))

    for raw_line in doodle.splitlines():
        lines.append(StyledLine(((raw_line.rstrip(), doodle_cls),)))

    return lines


def select_scenes(cfg: Config, rng: random.Random) -> list[Scene]:
    pool: list[tuple[str, str]] = [
        (cat, quote)
        for cat, quotes in QUOTES_BY_CATEGORY.items()
        for quote in quotes
    ]
    actual_count = min(cfg.num_scenes, len(pool))

    # Guarantee balanced category coverage when possible
    chosen_quotes: list[tuple[str, str]] = []
    categories = list(QUOTES_BY_CATEGORY.keys())
    per_cat = actual_count // len(categories)
    if per_cat >= 1:
        for cat in categories:
            picks = rng.sample(QUOTES_BY_CATEGORY[cat], k=min(per_cat, len(QUOTES_BY_CATEGORY[cat])))
            chosen_quotes.extend((cat, q) for q in picks)
        remaining_pool = [item for item in pool if item not in chosen_quotes]
        remainder = actual_count - len(chosen_quotes)
        if remainder > 0:
            chosen_quotes.extend(rng.sample(remaining_pool, k=remainder))
        rng.shuffle(chosen_quotes)
    else:
        chosen_quotes = rng.sample(pool, k=actual_count)

    if actual_count <= len(DOODLES):
        doodles = rng.sample(DOODLES, k=actual_count)
    else:
        doodles = [rng.choice(DOODLES) for _ in range(actual_count)]

    return [
        Scene(
            theme=THEMES[cat],
            lines=build_cowsay(quote, doodle, THEMES[cat], cfg.max_quote_width),
        )
        for (cat, quote), doodle in zip(chosen_quotes, doodles)
    ]


def compute_line_timings(
    lines: list[StyledLine],
    cfg: Config,
) -> list[tuple[float, float, float, float]]:
    """Return (type_start, type_end, del_start, del_end) in seconds for each line."""
    line_gaps_in = 0.02 * len(lines)
    line_gaps_out = 0.01 * len(lines)
    total_chars = sum(max(1, len(line)) for line in lines)

    raw_type = total_chars * cfg.type_sec_per_char + line_gaps_in
    raw_del = total_chars * cfg.delete_sec_per_char + line_gaps_out
    usable_window = cfg.scene_duration - (cfg.fade_duration * 2) - 0.8

    scale = 1.0
    if raw_type + raw_del > usable_window and usable_window > 0:
        scale = usable_window / (raw_type + raw_del)

    type_rate = cfg.type_sec_per_char * scale
    del_rate = cfg.delete_sec_per_char * scale

    type_timings: list[tuple[float, float]] = []
    t_cursor = cfg.fade_duration
    for line in lines:
        dur = max(1, len(line)) * type_rate
        type_timings.append((t_cursor, t_cursor + dur))
        t_cursor += dur + 0.02 * scale

    del_timings: list[tuple[float, float]] = [(0.0, 0.0)] * len(lines)
    d_cursor = cfg.scene_duration - cfg.fade_duration * 2
    # Walk backward in time from top line to bottom line so the bottom line deletes first
    for idx in range(len(lines)):
        dur = max(1, len(lines[idx])) * del_rate
        del_timings[idx] = (d_cursor - dur, d_cursor)
        d_cursor -= dur + 0.01 * scale

    return [
        (t_in_s, t_in_e, t_out_s, t_out_e)
        for (t_in_s, t_in_e), (t_out_s, t_out_e) in zip(type_timings, del_timings)
    ]


def render_svg(scenes: list[Scene], cfg: Config) -> str:
    num_scenes = len(scenes)
    total_duration = num_scenes * cfg.scene_duration
    slot_pct = 100.0 / num_scenes
    fade_pct = (cfg.fade_duration / total_duration) * 100.0

    max_cols = max(len(line) for scene in scenes for line in scene.lines)
    max_rows = max(len(scene.lines) for scene in scenes)

    width = max(cfg.card_width, int(max_cols * cfg.char_width + cfg.pad_x * 2 + 16))
    content_top = cfg.header_height + cfg.prompt_height + 22
    cursor_y = content_top + max_rows * cfg.line_height - 6
    progress_y = cursor_y + 24
    footer_y = progress_y + 2
    height = footer_y + cfg.footer_height

    clip_defs: list[str] = []
    scene_groups: list[str] = []
    css_rules: list[str] = []

    for theme in THEMES.values():
        css_rules.append(
            f"    .border-{theme.key} {{ fill: {theme.border}; opacity: 0.9; }}\n"
            f"    .doodle-{theme.key} {{ fill: {theme.accent}; font-weight: 600; }}\n"
            f"    .author-{theme.key} {{ fill: {theme.accent}; font-style: italic; font-weight: 500; opacity: 0.92; }}"
        )

    for s_idx, scene in enumerate(scenes):
        start_pct = s_idx * slot_pct
        end_pct = (s_idx + 1) * slot_pct
        vis_in_pct = start_pct + fade_pct
        vis_out_pct = end_pct - fade_pct

        if s_idx == 0:
            vis_keyframes = (
                f"0%, {vis_out_pct:.4f}% {{ opacity: 1; }}\n"
                f"      {end_pct:.4f}%, 100% {{ opacity: 0; }}"
            )
        else:
            vis_keyframes = (
                f"0%, {start_pct:.4f}% {{ opacity: 0; }}\n"
                f"      {vis_in_pct:.4f}%, {vis_out_pct:.4f}% {{ opacity: 1; }}\n"
                f"      {end_pct:.4f}%, 100% {{ opacity: 0; }}"
            )

        css_rules.append(
            f"    .scene-{s_idx} {{\n"
            f"      opacity: 0;\n"
            f"      animation: sceneVis-{s_idx} {total_duration:g}s linear infinite;\n"
            f"    }}\n"
            f"    @keyframes sceneVis-{s_idx} {{\n"
            f"      {vis_keyframes}\n"
            f"    }}"
        )

        timings = compute_line_timings(scene.lines, cfg)
        text_elements: list[str] = []

        for l_idx, (line, (t_in_s, t_in_e, t_out_s, t_out_e)) in enumerate(zip(scene.lines, timings)):
            y_pos = content_top + l_idx * cfg.line_height
            line_len = max(1, len(line))
            line_width = int(len(line) * cfg.char_width + 20)

            p_in_s = start_pct + (t_in_s / total_duration) * 100.0
            p_in_e = start_pct + (t_in_e / total_duration) * 100.0
            p_out_s = start_pct + (t_out_s / total_duration) * 100.0
            p_out_e = start_pct + (t_out_e / total_duration) * 100.0

            clip_id = f"clip-{s_idx}-{l_idx}"
            rect_cls = f"rev-{s_idx}-{l_idx}"

            clip_defs.append(
                f'    <clipPath id="{clip_id}">'
                f'<rect class="{rect_cls}" x="{cfg.pad_x}" y="{y_pos - 15}" '
                f'width="0" height="{cfg.line_height}" />'
                f"</clipPath>"
            )

            spans = "".join(
                f'<tspan class="{cls}">{html.escape(seg_text)}</tspan>'
                for seg_text, cls in line.segments
            )
            text_elements.append(
                f'    <text x="{cfg.pad_x}" y="{y_pos}" class="mono-line" '
                f'clip-path="url(#{clip_id})">{spans}</text>'
            )

            css_rules.append(
                f"    .{rect_cls} {{\n"
                f"      animation: typeDel-{s_idx}-{l_idx} {total_duration:g}s "
                f"steps({line_len}, end) infinite;\n"
                f"    }}\n"
                f"    @keyframes typeDel-{s_idx}-{l_idx} {{\n"
                f"      0%, {p_in_s:.4f}% {{ width: 0px; }}\n"
                f"      {p_in_e:.4f}%, {p_out_s:.4f}% {{ width: {line_width}px; }}\n"
                f"      {p_out_e:.4f}%, 100% {{ width: 0px; }}\n"
                f"    }}"
            )

        # Dynamic category pill + scene counter in header
        pill_text = scene.theme.label
        pill_w = len(pill_text) * 7 + 16
        counter_x = width - 20
        pill_x = counter_x - 62 - pill_w
        header_badges = [
            f'    <rect x="{pill_x}" y="11" width="{pill_w}" height="18" rx="9" '
            f'fill="{scene.theme.pill_bg}" stroke="{scene.theme.border}" stroke-width="0.9" />',
            f'    <text x="{pill_x + pill_w / 2:.1f}" y="23.5" text-anchor="middle" '
            f'class="pill-text" fill="{scene.theme.accent}">{pill_text}</text>',
            f'    <text x="{counter_x}" y="24" text-anchor="end" '
            f'class="header-title">[{s_idx + 1:02d}/{num_scenes:02d}]</text>',
        ]

        group_body = "\n".join([*header_badges, *text_elements])
        scene_groups.append(f'  <g class="scene-{s_idx}">\n{group_body}\n  </g>')

    font_stack = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, monospace"
    safe_title = html.escape(cfg.title)
    prompt_y = cfg.header_height + 24

    return f"""<svg xmlns="{SVG_NS}" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <style>
    .card-bg {{
      fill: url(#bg-grad);
      stroke: #30363d;
      stroke-width: 1.5;
    }}
    .header-line {{
      stroke: #21262d;
      stroke-width: 1;
    }}
    .header-title {{
      font-family: {font_stack};
      font-size: 12px;
      fill: #8b949e;
      font-weight: 500;
    }}
    .pill-text {{
      font-family: {font_stack};
      font-size: 10.5px;
      font-weight: 600;
    }}
    .prompt-line {{
      font-family: {font_stack};
      font-size: 12.5px;
      white-space: pre;
    }}
    .prompt-user {{ fill: #3fb950; font-weight: 600; }}
    .prompt-sep {{ fill: #8b949e; }}
    .prompt-dir {{ fill: #58a6ff; font-weight: 600; }}
    .prompt-cmd {{ fill: #c9d1d9; }}
    .mono-line {{
      font-family: {font_stack};
      font-size: {cfg.font_size}px;
      white-space: pre;
    }}
    .quote-text {{
      fill: #f0f6fc;
      font-weight: 700;
    }}
    .cursor-prompt {{
      font-family: {font_stack};
      font-size: {cfg.font_size}px;
      fill: #3fb950;
      font-weight: 700;
    }}
    .cursor {{
      fill: #58a6ff;
      animation: blink 1s step-end infinite;
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    .progress-bar {{
      fill: url(#progress-grad);
      animation: sceneProgress {cfg.scene_duration:g}s linear infinite;
    }}
    @keyframes sceneProgress {{
      0% {{ width: 0px; }}
      98% {{ width: {width - 2}px; }}
      100% {{ width: 0px; }}
    }}
    .footer-text {{
      font-family: {font_stack};
      font-size: 11px;
      fill: #8b949e;
    }}
    .footer-accent {{
      font-family: {font_stack};
      font-size: 11px;
      fill: #c9d1d9;
      font-weight: 600;
    }}
{chr(10).join(css_rules)}
  </style>

  <defs>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117" />
      <stop offset="55%" stop-color="#101722" />
      <stop offset="100%" stop-color="#0d1117" />
    </linearGradient>

    <radialGradient id="ambient-glow" cx="50%" cy="0%" r="75%">
      <stop offset="0%" stop-color="#58a6ff" stop-opacity="0.10" />
      <stop offset="60%" stop-color="#a371f7" stop-opacity="0.03" />
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0" />
    </radialGradient>

    <linearGradient id="progress-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#58a6ff" />
      <stop offset="50%" stop-color="#a371f7" />
      <stop offset="100%" stop-color="#3fb950" />
    </linearGradient>

    <pattern id="dot-grid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="10" cy="10" r="0.8" fill="#30363d" opacity="0.45" />
    </pattern>

    <clipPath id="card-clip">
      <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" ry="12" />
    </clipPath>

{chr(10).join(clip_defs)}
  </defs>

  <!-- Terminal Window Frame -->
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" ry="12" class="card-bg" />

  <g clip-path="url(#card-clip)">
    <!-- Subtle Ambient Glow & Dot Grid Texture -->
    <rect x="1" y="1" width="{width - 2}" height="{height - 2}" fill="url(#ambient-glow)" />
    <rect x="1" y="{cfg.header_height}" width="{width - 2}" height="{progress_y - cfg.header_height}" fill="url(#dot-grid)" />

    <!-- Header Bar -->
    <rect x="1" y="1" width="{width - 2}" height="{cfg.header_height - 1}" fill="#161b22" opacity="0.72" />
    <circle cx="22" cy="20" r="5.5" fill="#ff5f56" />
    <circle cx="40" cy="20" r="5.5" fill="#ffbd2e" />
    <circle cx="58" cy="20" r="5.5" fill="#27c93f" />
    <text x="{width // 2}" y="24" text-anchor="middle" class="header-title">{safe_title}</text>
    <line x1="1" y1="{cfg.header_height}" x2="{width - 1}" y2="{cfg.header_height}" class="header-line" />

    <!-- Shell Command Line -->
    <text x="{cfg.pad_x}" y="{prompt_y}" class="prompt-line"><tspan class="prompt-user">farid@strategy</tspan><tspan class="prompt-sep">:</tspan><tspan class="prompt-dir">~/motd</tspan><tspan class="prompt-sep">$ </tspan><tspan class="prompt-cmd">cowsay --random</tspan></text>

    <!-- Animated Scenes -->
{chr(10).join(scene_groups)}

    <!-- Persistent Blinking Prompt -->
    <text x="{cfg.pad_x}" y="{cursor_y + 12}" class="cursor-prompt">❯</text>
    <rect x="{cfg.pad_x + 16}" y="{cursor_y}" width="8" height="15" rx="1.5" class="cursor" />

    <!-- Scene Progress Bar -->
    <rect x="1" y="{progress_y}" width="{width - 2}" height="2" fill="#21262d" />
    <rect x="1" y="{progress_y}" width="0" height="2" class="progress-bar" />

    <!-- tmux-style Status Footer -->
    <rect x="1" y="{footer_y}" width="{width - 2}" height="{cfg.footer_height}" fill="#161b22" opacity="0.85" />
    <circle cx="20" cy="{footer_y + 14}" r="3.5" fill="#3fb950" />
    <text x="30" y="{footer_y + 18}" class="footer-accent">zsh</text>
    <text x="58" y="{footer_y + 18}" class="footer-text">│  utf-8  │  cs × business strategy</text>
    <text x="{width - 20}" y="{footer_y + 18}" text-anchor="end" class="footer-text">{num_scenes} scenes  ·  updated daily</text>
  </g>

  <!-- Crisp Outer Border on Top -->
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" ry="12" fill="none" stroke="#30363d" stroke-width="1.5" />
</svg>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate animated cowsay SVG.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("assets/typing-quote.svg"),
        help="Destination SVG file path.",
    )
    parser.add_argument(
        "--scenes",
        type=int,
        default=12,
        help="Number of scenes to include in the animation loop.",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=16.0,
        help="Duration of each scene in seconds.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional RNG seed for reproducible output.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = Config(num_scenes=args.scenes, scene_duration=args.duration)
    rng = random.Random(args.seed)
    scenes = select_scenes(cfg, rng)
    svg = render_svg(scenes, cfg)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
