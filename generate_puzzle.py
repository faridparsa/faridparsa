#!/usr/bin/env python3
"""Generate adaptive light/dark daily classic chess study SVG cards."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
import html
from pathlib import Path
import textwrap

SVG_NS = "http://www.w3.org/2000/svg"


@dataclass(frozen=True)
class Puzzle:
    number: int
    title: str
    attribution: str
    fen: str
    prompt: str
    solution: str


@dataclass(frozen=True)
class Quote:
    text: str
    author: str


# Verified classic Mate-in-2 positions
PUZZLES: list[Puzzle] = [
    Puzzle(
        number=1,
        title="The Opera Finale",
        attribution="Paul Morphy · Paris, 1858",
        fen="4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 0 16",
        prompt="White to move · Mate in 2",
        solution="1. Qb8+ Nxb8  2. Rd8#",
    ),
    Puzzle(
        number=2,
        title="Philidor's Legacy",
        attribution="Smothered Mate Study",
        fen="5r1k/6pp/7N/8/2Q5/8/6PP/6K1 w - - 0 1",
        prompt="White to move · Mate in 2",
        solution="1. Qg8+ Rxg8  2. Nf7#",
    ),
    Puzzle(
        number=3,
        title="Anastasia's Mate",
        attribution="Classic Rook & Knight Pattern",
        fen="r4r1k/ppp1N1pp/8/7Q/4R3/8/PPP2PPP/6K1 w - - 0 1",
        prompt="White to move · Mate in 2",
        solution="1. Qxh7+ Kxh7  2. Rh4#",
    ),
    Puzzle(
        number=4,
        title="Boden's Mate",
        attribution="Samuel Boden · London, 1853",
        fen="2kr4/pp1n1ppp/2p5/8/5B2/5Q2/PPP2PPP/5BK1 w - - 0 1",
        prompt="White to move · Mate in 2",
        solution="1. Qxc6+ bxc6  2. Ba6#",
    ),
    Puzzle(
        number=5,
        title="Back-Rank Deflection",
        attribution="Classic Endgame Tactic",
        fen="3r2k1/5ppp/8/8/8/8/4QPPP/4R1K1 w - - 0 1",
        prompt="White to move · Mate in 2",
        solution="1. Qe8+ Rxe8  2. Rxe8#",
    ),
    Puzzle(
        number=6,
        title="Légal's Mate",
        attribution="Sire de Légal · Paris, 1750",
        fen="r2qkbnr/ppp2ppp/2np4/4N3/2B1P3/2N5/PPPP1PPP/R1BbK2R w KQkq - 0 6",
        prompt="White to move · Mate in 2",
        solution="1. Bxf7+ Ke7  2. Nd5#",
    ),
]

# 29 curated quotes across Chess, Computer Science, and Strategy/Technology
# (coprime to 6 puzzles -> 174 unique daily combinations)
QUOTES: list[Quote] = [
    # Chess Players
    Quote("Without the element of enjoyment, it is not worth trying to excel at anything.", "Garry Kasparov"),
    Quote("You have to have a good memory, concentration, imagination, and a strong will.", "Magnus Carlsen"),
    Quote("Tactics flow from a superior position.", "Bobby Fischer"),
    Quote("You must take your opponent into a deep dark forest where 2+2=5.", "Mikhail Tal"),
    Quote("You may learn much more from a game you lose than from a game you win.", "José Raúl Capablanca"),
    Quote("Chess is the art of analysis.", "Mikhail Botvinnik"),
    Quote("When you see a good move, look for a better one.", "Emanuel Lasker"),
    Quote("Strategy requires thought; tactics require observation.", "Max Euwe"),
    Quote("Confidence is very important—even pretending to be confident.", "Viswanathan Anand"),
    Quote("Critical thinking is the most important factor with chess.", "Hikaru Nakamura"),

    # Computer Scientists & Thinkers
    Quote("Information is the resolution of uncertainty.", "Claude Shannon"),
    Quote("We can only see a short distance ahead, but we can see plenty there that needs to be done.", "Alan Turing"),
    Quote("In mathematics you don't understand things. You just get used to them.", "John von Neumann"),
    Quote("A wealth of information creates a poverty of attention.", "Herbert Simon"),
    Quote("Step one, solve intelligence; step two, use it to solve everything else.", "Demis Hassabis"),
    Quote("Simplicity is prerequisite for reliability.", "Edsger Dijkstra"),
    Quote("Premature optimization is the root of all evil.", "Donald Knuth"),
    Quote("The purpose of computing is insight, not numbers.", "Richard Hamming"),
    Quote("The best way to predict the future is to invent it.", "Alan Kay"),
    Quote("All models are wrong, but some are useful.", "George Box"),

    # Technology & Business Leaders
    Quote("Success breeds complacency. Complacency breeds failure. Only the paranoid survive.", "Andy Grove"),
    Quote("Efficiency is doing things right; effectiveness is doing the right things.", "Peter Drucker"),
    Quote("The essence of strategy is choosing what not to do.", "Michael Porter"),
    Quote("Show me the incentive and I will show you the outcome.", "Charlie Munger"),
    Quote("Simple can be harder than complex: you have to work hard to get your thinking clean.", "Steve Jobs"),
    Quote("Good intentions don't work; mechanisms do.", "Jeff Bezos"),
    Quote("We're moving from a world where we have to understand computers to one where they understand us.", "Jensen Huang"),
    Quote("We should spend more time studying how progress happens.", "Patrick Collison"),
    Quote("Live in the future, then build what's missing.", "Paul Graham"),
]


@dataclass(frozen=True)
class PuzzlePalette:
    name: str
    bg_start: str
    bg_end: str
    border: str
    light_sq: str
    dark_sq: str
    board_border: str
    white_fill: str
    white_stroke: str
    black_fill: str
    black_stroke: str
    accent: str
    accent_secondary: str
    pill_bg: str
    text_primary: str
    text_muted: str
    divider: str


DARK = PuzzlePalette(
    name="dark",
    bg_start="#0d1117",
    bg_end="#111824",
    border="#30363d",
    light_sq="#212b38",
    dark_sq="#151c26",
    board_border="#364152",
    white_fill="#f0f6fc",
    white_stroke="#0d1117",
    black_fill="#0b1017",
    black_stroke="#79c0ff",
    accent="#58a6ff",
    accent_secondary="#3fb950",
    pill_bg="#142338",
    text_primary="#f0f6fc",
    text_muted="#8b949e",
    divider="#263040",
)

LIGHT = PuzzlePalette(
    name="light",
    bg_start="#ffffff",
    bg_end="#f6f8fa",
    border="#d0d7de",
    light_sq="#f3f6f9",
    dark_sq="#d5dfe9",
    board_border="#b6c2cf",
    white_fill="#ffffff",
    white_stroke="#1f2328",
    black_fill="#1f2328",
    black_stroke="#1f2328",
    accent="#0969da",
    accent_secondary="#1a7f37",
    pill_bg="#ddf4ff",
    text_primary="#1f2328",
    text_muted="#57606a",
    divider="#d8dee4",
)

# Clean minimalist Staunton vector paths in a 45x45 coordinate space
PIECE_PATHS: dict[str, str] = {
    "K": (
        '<path d="M22.5 11.6V6M20 8h5" fill="none" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M22.5 25s4.5-7.5 3-10.5c0 0-1-2.5-3-2.5s-3 2.5-3 2.5c-1.5 3 3 10.5 3 10.5"/>'
        '<path d="M12.5 37c5.5 3.5 14.5 3.5 20 0v-7s9-4.5 6-10.5c-4-6.5-13.5-3.5-16 4V27v-3.5c-2.5-7.5-12-10.5-16-4-3 6 6 10.5 6 10.5v7z"/>'
    ),
    "Q": (
        '<circle cx="6" cy="12" r="2.2"/>'
        '<circle cx="14" cy="9" r="2.2"/>'
        '<circle cx="22.5" cy="8" r="2.2"/>'
        '<circle cx="31" cy="9" r="2.2"/>'
        '<circle cx="39" cy="12" r="2.2"/>'
        '<path d="M9 26c8.5-1.5 21-1.5 27 0l2.5-12.5L31 25l-.3-14.1-5.2 13.6-3-14.5-3 14.5-5.2-13.6L14 25 6.5 13.5 9 26z"/>'
        '<path d="M9 26c0 2 1.5 2 2.5 4 1 1.5 1 1 .5 3.5-1.5 1-1.5 2.5-1.5 2.5-1.5 1.5.5 2.5.5 2.5 6.5 1 16.5 1 23 0 0 0 1.5-1 0-2.5 0 0 .5-1.5-1-2.5-.5-2.5-.5-2 .5-3.5 1-2 2.5-2 2.5-4-8.5-1.5-18.5-1.5-27 0z"/>'
    ),
    "R": (
        '<path d="M9 39h27v-3H9v3zM12 36v-4h21v4H12zM11 14V9h4v2h5V9h5v2h5V9h4v5"/>'
        '<path d="M34 14l-3 3H14l-3-3"/>'
        '<path d="M31 17v12.5H14V17"/>'
        '<path d="M31 29.5l1.5 2.5h-20l1.5-2.5"/>'
    ),
    "B": (
        '<path d="M9 36c3.39-.97 10.11.43 13.5-2 3.39 2.43 10.11 1.03 13.5 2 0 0 1.65.54 3 2-.68.97-1.65.99-3 .5-3.39-.97-10.11.46-13.5-1-3.39 1.46-10.11.03-13.5 1-1.35.49-2.32.47-3-.5 1.35-1.46 3-2 3-2z"/>'
        '<path d="M15 32c2.5 2.5 12.5 2.5 15 0 .5-1.5 0-2 0-2 0-2.5-2.5-4-2.5-4 5.5-1.5 6-11.5-5-15.5-11 4-10.5 14-5 15.5 0 0-2.5 1.5-2.5 4 0 0-.5.5 0 2z"/>'
        '<circle cx="22.5" cy="8" r="2.5"/>'
    ),
    "N": (
        '<path d="M22 10c10.5 1 16.5 8 16 29H15c0-9 10-6.5 8-21"/>'
        '<path d="M24 18c.38 2.91-5.55 7.37-8 9-3 2-2.82 4.34-5 4-1.04-.94 1.41-3.04 0-3-1 0 .19 1.23-1 2-1 0-4 1-4-4 0-2 6-12 6-12s1.89-1.9 2-3.5c-.73-.99-.5-2-.5-3 1-1 3 2.5 3 2.5h2s.78-1.99 2.5-3c1 0 1 3 1 3"/>'
    ),
    "P": (
        '<path d="M22.5 9c-2.21 0-4 1.79-4 4 0 .89.29 1.71.78 2.38C17.33 16.5 16 18.59 16 21c0 2.03.94 3.84 2.41 5.03-3 1.06-7.41 5.55-7.41 13.47h23c0-7.92-4.41-12.41-7.41-13.47 1.47-1.19 2.41-3 2.41-5.03 0-2.41-1.33-4.5-3.28-5.62.49-.67.78-1.49.78-2.38 0-2.21-1.79-4-4-4z"/>'
    ),
}


def parse_fen_board(fen: str) -> list[list[str | None]]:
    board_part = fen.split()[0]
    rows: list[list[str | None]] = []
    for rank_str in board_part.split("/"):
        row: list[str | None] = []
        for ch in rank_str:
            if ch.isdigit():
                row.extend([None] * int(ch))
            else:
                row.append(ch)
        rows.append(row)
    return rows


def render_puzzle_svg(puzzle: Puzzle, quote: Quote, p: PuzzlePalette) -> str:
    width, height = 820, 316
    board_size = 224
    cell = board_size / 8  # 28px
    board_x, board_y = 44, 40

    squares: list[str] = []
    for r in range(8):
        for c in range(8):
            fill = p.light_sq if (r + c) % 2 == 0 else p.dark_sq
            squares.append(
                f'    <rect x="{board_x + c * cell:.1f}" y="{board_y + r * cell:.1f}" '
                f'width="{cell:.1f}" height="{cell:.1f}" fill="{fill}" />'
            )

    coords: list[str] = []
    for i, file_ch in enumerate("abcdefgh"):
        cx = board_x + (i + 0.5) * cell
        coords.append(
            f'    <text x="{cx:.1f}" y="{board_y + board_size + 15}" '
            f'text-anchor="middle" class="coord">{file_ch}</text>'
        )
    for i, rank_ch in enumerate("87654321"):
        cy = board_y + (i + 0.5) * cell + 3
        coords.append(
            f'    <text x="{board_x - 10}" y="{cy:.1f}" '
            f'text-anchor="end" class="coord">{rank_ch}</text>'
        )

    board = parse_fen_board(puzzle.fen)
    pieces_svg: list[str] = []
    scale = (cell * 0.84) / 45.0
    offset = (cell - 45.0 * scale) / 2.0

    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if not piece:
                continue
            is_white = piece.isupper()
            fill = p.white_fill if is_white else p.black_fill
            stroke = p.white_stroke if is_white else p.black_stroke
            px = board_x + c * cell + offset
            py = board_y + r * cell + offset
            pieces_svg.append(
                f'    <g transform="translate({px:.2f}, {py:.2f}) scale({scale:.4f})" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="1.6" stroke-linejoin="round">'
                f"{PIECE_PATHS[piece.upper()]}"
                f"</g>"
            )

    wrapped_quote = textwrap.wrap(f"“{quote.text}”", width=62)
    quote_lines_svg: list[str] = []
    q_y = 248
    for idx, q_line in enumerate(wrapped_quote[:2]):
        quote_lines_svg.append(
            f'    <text x="0" y="{q_y + idx * 17}" class="quote">{html.escape(q_line)}</text>'
        )
    author_y = q_y + len(wrapped_quote[:2]) * 17 + 4

    right_x = 324

    return f"""<svg xmlns="{SVG_NS}" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <linearGradient id="bg-{p.name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p.bg_start}" />
      <stop offset="100%" stop-color="{p.bg_end}" />
    </linearGradient>
    <linearGradient id="accent-{p.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p.accent}" />
      <stop offset="100%" stop-color="{p.accent_secondary}" />
    </linearGradient>
  </defs>

  <style>
    .coord {{
      font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
      font-size: 9.5px;
      fill: {p.text_muted};
      opacity: 0.72;
    }}
    .kicker {{
      font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
      font-size: 10.5px;
      letter-spacing: 2.2px;
      fill: {p.text_muted};
      font-weight: 600;
    }}
    .pill-text {{
      font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
      font-size: 10.5px;
      font-weight: 600;
      fill: {p.accent};
    }}
    .title {{
      font-family: Georgia, 'Times New Roman', serif;
      font-size: 27px;
      fill: {p.text_primary};
      font-weight: 400;
    }}
    .attr {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
      font-size: 13px;
      fill: {p.text_muted};
    }}
    .prompt {{
      font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
      font-size: 13px;
      fill: {p.text_primary};
      font-weight: 600;
    }}
    .quote {{
      font-family: Georgia, 'Times New Roman', serif;
      font-size: 12.5px;
      font-style: italic;
      fill: {p.text_muted};
    }}
    .quote-author {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
      font-size: 11px;
      letter-spacing: 0.6px;
      fill: {p.text_muted};
      opacity: 0.85;
    }}
  </style>

  <!-- Architectural Card Frame -->
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="10" ry="10"
        fill="url(#bg-{p.name})" stroke="{p.border}" stroke-width="1" />

  <!-- Minimalist Chessboard -->
  <g>
{chr(10).join(squares)}
    <rect x="{board_x}" y="{board_y}" width="{board_size}" height="{board_size}"
          fill="none" stroke="{p.board_border}" stroke-width="1.2" />
{chr(10).join(coords)}
{chr(10).join(pieces_svg)}
  </g>

  <!-- Vertical Hairline Divider -->
  <line x1="296" y1="36" x2="296" y2="{height - 36}" stroke="{p.divider}" stroke-width="1" />

  <!-- Editorial Study Details -->
  <g transform="translate({right_x}, 0)">
    <text x="0" y="56" class="kicker">DAILY STUDY  ·  NO. {puzzle.number:02d}</text>
    <rect x="334" y="42" width="122" height="22" rx="11"
          fill="{p.pill_bg}" stroke="{p.accent}" stroke-width="0.8" />
    <text x="395" y="56.5" text-anchor="middle" class="pill-text">MATE IN 2</text>

    <line x1="0" y1="76" x2="48" y2="76" stroke="url(#accent-{p.name})" stroke-width="2" stroke-linecap="round" />

    <text x="0" y="120" class="title">{html.escape(puzzle.title)}</text>
    <text x="0" y="146" class="attr">{html.escape(puzzle.attribution)}</text>

    <rect x="0" y="170" width="246" height="34" rx="6"
          fill="{p.pill_bg}" opacity="0.55" stroke="{p.divider}" stroke-width="1" />
    <circle cx="16" cy="187" r="4" fill="{p.white_fill}" stroke="{p.white_stroke}" stroke-width="1" />
    <text x="29" y="191.5" class="prompt">{html.escape(puzzle.prompt)}</text>

    <line x1="0" y1="226" x2="456" y2="226" stroke="{p.divider}" stroke-width="1" />

{chr(10).join(quote_lines_svg)}
    <text x="0" y="{author_y}" class="quote-author">— {html.escape(quote.author)}</text>
  </g>
</svg>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate daily classic chess study SVGs.")
    parser.add_argument(
        "--puzzle-index",
        type=int,
        default=None,
        help="Optional 0-based puzzle index (defaults to rotating daily by date).",
    )
    parser.add_argument(
        "--quote-index",
        type=int,
        default=None,
        help="Optional 0-based quote index (defaults to rotating daily by date).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ordinal = date.today().toordinal()
    p_idx = args.puzzle_index if args.puzzle_index is not None else ordinal % len(PUZZLES)
    q_idx = args.quote_index if args.quote_index is not None else ordinal % len(QUOTES)

    puzzle = PUZZLES[p_idx % len(PUZZLES)]
    quote = QUOTES[q_idx % len(QUOTES)]

    out_dir = Path("assets")
    out_dir.mkdir(parents=True, exist_ok=True)
    for palette in (DARK, LIGHT):
        target = out_dir / f"puzzle-{palette.name}.svg"
        target.write_text(render_puzzle_svg(puzzle, quote, palette), encoding="utf-8")


if __name__ == "__main__":
    main()
