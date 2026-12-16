#!/usr/bin/env python3
"""Generate adaptive light/dark daily classic chess study SVG cards."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
import html
from pathlib import Path
import random
import re
import textwrap
from urllib.parse import urlencode

SVG_NS = "http://www.w3.org/2000/svg"


@dataclass(frozen=True)
class Study:
    number: int
    title: str
    attribution: str
    fen: str
    tag: str
    prompt: str
    key_move: str
    chess_com_id: int | None = None
    search_p1: str = ""
    search_p2: str = ""
    search_year: int | None = None

    @property
    def chess_com_url(self) -> str:
        if self.chess_com_id is not None:
            return f"https://www.chess.com/games/view/{self.chess_com_id}"
        params: dict[str, str] = {}
        if self.search_p1:
            params["p1"] = self.search_p1
        if self.search_p2:
            params["p2"] = self.search_p2
        if self.search_year is not None:
            params["year"] = str(self.search_year)
        return f"https://www.chess.com/games/search?{urlencode(params)}"


@dataclass(frozen=True)
class Quote:
    text: str
    author: str


# 30 verified iconic games from chess history (1750–2017)
# Coprime to 29 quotes -> 870 unique daily combinations
STUDIES: list[Study] = [
    Study(
        number=1,
        title="Légal's Mate",
        attribution="Sire de Légal vs. Saint Brie · Paris, 1750",
        fen="rn1qkbnr/ppp2p1p/3p2p1/4N3/2B1P3/2N5/PPPP1PPP/R1BbK2R w - - 0 6",
        tag="MATE IN 2",
        prompt="White to move · Mate in 2",
        key_move="6. Bxf7+ Ke7 7. Nd5#",
        search_p1="Legal",
    ),
    Study(
        number=2,
        title="The Immortal Game",
        attribution="Anderssen vs. Kieseritzky · London, 1851",
        fen="r1bk2nr/p2p1pNp/n2B4/1p1NP2P/6P1/3P1Q2/P1P1K3/q5b1 w - - 0 22",
        tag="MATE IN 2",
        prompt="White to move · Mate in 2",
        key_move="22. Qf6+ Nxf6 23. Be7#",
        chess_com_id=14447443,
    ),
    Study(
        number=3,
        title="The Evergreen Game",
        attribution="Anderssen vs. Dufresne · Berlin, 1852",
        fen="1r2k1r1/pbppnp1p/1b3P2/8/Q7/B1PB1q2/P4PPP/3R2K1 w - - 0 21",
        tag="MATE IN 4",
        prompt="White to move · Mate in 4",
        key_move="21. Qxd7+ Kxd7 22. Bf5+ Ke8 23. Bd7+ Kf8 24. Bxe7#",
        chess_com_id=520,
    ),
    Study(
        number=4,
        title="Boden's Mate",
        attribution="Schulder vs. Samuel Boden · London, 1853",
        fen="2k1rb1r/ppp3pp/2n2q2/3B1b2/5P2/2P1BQ2/PP1N1P1P/2KR3R b - - 0 14",
        tag="MATE IN 2",
        prompt="Black to move · Mate in 2",
        key_move="14... Qxc3+ 15. bxc3 Ba3#",
        search_p1="Schulder",
        search_p2="Boden",
        search_year=1853,
    ),
    Study(
        number=5,
        title="Morphy's Queen Sacrifice",
        attribution="Louis Paulsen vs. Paul Morphy · New York, 1857",
        fen="4r1k1/p1pb1ppp/Qbp1r3/8/1P6/2Pq1B2/R2P1PPP/2B2RK1 b - - 0 17",
        tag="QUEEN SACRIFICE",
        prompt="Black to move · Find the sacrifice",
        key_move="17... Qxf3!!",
        search_p1="Louis Paulsen",
        search_p2="Paul Morphy",
        search_year=1857,
    ),
    Study(
        number=6,
        title="The Opera Game",
        attribution="Paul Morphy · Paris, 1858",
        fen="4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 0 16",
        tag="MATE IN 2",
        prompt="White to move · Mate in 2",
        key_move="16. Qb8+ Nxb8 17. Rd8#",
        chess_com_id=765,
    ),
    Study(
        number=7,
        title="Double Bishop Sacrifice",
        attribution="Emanuel Lasker vs. Johann Bauer · Amsterdam, 1889",
        fen="r4rk1/1b2bppp/ppq1p3/2ppB2n/5P2/1P1BP3/P1PPQ1PP/R4RK1 w - - 0 15",
        tag="BRILLIANCY",
        prompt="White to move · Strip the kingside",
        key_move="15. Bxh7+ Kxh7 16. Qxh5+ Kg8 17. Bxg7!",
        search_p1="Emanuel Lasker",
        search_p2="Bauer",
        search_year=1889,
    ),
    Study(
        number=8,
        title="The Immortal Rook",
        attribution="Steinitz vs. von Bardeleben · Hastings, 1895",
        fen="r1r1k3/pp1qn2p/5pp1/3p2N1/6Q1/8/PP3PPP/2R1R1K1 w - - 0 22",
        tag="ROOK SACRIFICE",
        prompt="White to move · Unstoppable attack",
        key_move="22. Rxe7+!!",
        chess_com_id=5146,
    ),
    Study(
        number=9,
        title="Rubinstein's Immortal",
        attribution="Rotlewi vs. Akiba Rubinstein · Łódź, 1907",
        fen="2rr2k1/1b3ppp/pb2p3/1p2P3/1P2BPnq/P1N3P1/1B2Q2P/R4R1K b - - 0 22",
        tag="COMBINATION",
        prompt="Black to move · Find the combination",
        key_move="22... Rxc3! 23. gxh4 Rd2!!",
        chess_com_id=9644,
    ),
    Study(
        number=10,
        title="Réti vs. Tartakower",
        attribution="Richard Réti vs. Savielly Tartakower · Vienna, 1910",
        fen="rnb1kb1r/pp3ppp/2p5/4q3/4n3/3Q4/PPPB1PPP/2KR1BNR w - - 0 9",
        tag="MATE IN 3",
        prompt="White to move · Mate in 3",
        key_move="9. Qd8+ Kxd8 10. Bg5+ Ke8 11. Rd8#",
        chess_com_id=15775823,
    ),
    Study(
        number=11,
        title="The Gold Coin Game",
        attribution="Levitsky vs. Frank Marshall · Breslau, 1912",
        fen="5rk1/pp4pp/4p3/2R3Q1/3n4/6qr/P1P2PPP/5RK1 w - - 2 24",
        tag="QUEEN SACRIFICE",
        prompt="Position after 23... Qg3!!",
        key_move="23... Qg3!! (0-1)",
        search_p1="Levitsky",
        search_p2="Frank Marshall",
        search_year=1912,
    ),
    Study(
        number=12,
        title="The King-Hunt Mate",
        attribution="Edward Lasker vs. George Thomas · London, 1912",
        fen="rn3r2/pbppq1p1/1p2pN2/8/3P2NP/6P1/PPPKBP1R/R5k1 b - - 6 18",
        tag="KING HUNT",
        prompt="Final position · 18. Kd2#",
        key_move="11. Qxh7+ Kxh7 ... 18. Kd2#",
        search_p1="Edward Lasker",
        search_p2="George Thomas",
        search_year=1912,
    ),
    Study(
        number=13,
        title="The Marshall Attack",
        attribution="Capablanca vs. Frank Marshall · New York, 1918",
        fen="r1b2rk1/2p2ppp/p2b4/1p6/3P3q/1BP2Q1P/PP3nP1/RNB1R1K1 w - - 0 16",
        tag="DEFENSE",
        prompt="White to move · Refute the sacrifice",
        key_move="16. Re2!",
        chess_com_id=15758351,
    ),
    Study(
        number=14,
        title="Adams vs. Torre",
        attribution="Edwin Adams vs. Carlos Torre · New Orleans, 1920",
        fen="2r1r1k1/1p3ppp/3p1b2/pq1P4/6Q1/5N2/PP2RPPP/4R1K1 w - - 2 18",
        tag="DEFLECTION",
        prompt="White to move · Back-rank overload",
        key_move="18. Qg4! Qb5 19. Qc4!",
        search_p1="Adams",
        search_p2="Carlos Torre",
        search_year=1920,
    ),
    Study(
        number=15,
        title="The Immortal Zugzwang",
        attribution="Sämisch vs. Aron Nimzowitsch · Copenhagen, 1923",
        fen="6k1/3q2pp/p2bp3/3p1r2/1p1Pp3/3bQ1PP/PP1B1rB1/1N2R1RK b - - 0 25",
        tag="ZUGZWANG",
        prompt="Black to move · Quiet winning move",
        key_move="25... h6!! (0-1)",
        chess_com_id=15831,
    ),
    Study(
        number=16,
        title="Capablanca's King Walk",
        attribution="Capablanca vs. Tartakower · New York, 1924",
        fen="5k2/p1p4R/1pr5/3p1pP1/P2P1P2/2P2K2/8/8 w - - 0 35",
        tag="ENDGAME",
        prompt="White to move · Activate the king",
        key_move="35. Kg3! Rxc3+ 36. Kh4",
        chess_com_id=15764511,
    ),
    Study(
        number=17,
        title="Baden-Baden Immortal",
        attribution="Réti vs. Alexander Alekhine · Baden-Baden, 1925",
        fen="r5k1/1pq2pp1/2p2n2/1PNn4/2QN2b1/4r1P1/3RPP2/2R3KB w - - 1 27",
        tag="COMBINATION",
        prompt="Position after 26... Re3!!",
        key_move="26... Re3!!",
        chess_com_id=17069,
    ),
    Study(
        number=18,
        title="The Peruvian Immortal",
        attribution="Esteban Canal vs. NN · Budapest, 1934",
        fen="2kr2nr/pp1n1ppp/2p1p3/8/1P1P1B2/2N2Q1P/1PPKBPP1/7q w - - 0 13",
        tag="MATE IN 2",
        prompt="White to move · Mate in 2",
        key_move="13. Qxc6+ bxc6 14. Ba6#",
        search_p1="Esteban Canal",
        search_year=1934,
    ),
    Study(
        number=19,
        title="Botvinnik's Masterpiece",
        attribution="Botvinnik vs. Capablanca · AVRO, 1938",
        fen="8/p3q1kp/1p2Pnp1/3pQ3/2pP4/BnP3N1/6PP/6K1 b - - 1 30",
        tag="DEFLECTION",
        prompt="Position after 30. Ba3!!",
        key_move="30. Ba3!! Qxa3 31. Nh5+!",
        chess_com_id=29949,
    ),
    Study(
        number=20,
        title="The Game of the Century",
        attribution="Donald Byrne vs. Bobby Fischer · New York, 1956",
        fen="r3r1k1/pp3pbp/1qp1b1p1/2B5/2BP4/Q1n2N2/P4PPP/3R1K1R w - - 4 18",
        tag="QUEEN SACRIFICE",
        prompt="Position after 17... Be6!!",
        key_move="17... Be6!!",
        chess_com_id=75289,
    ),
    Study(
        number=21,
        title="Sousse Brilliancy",
        attribution="Bobby Fischer vs. Myagmarsuren · Sousse, 1967",
        fen="2r2qk1/r4p1Q/b3pBp1/n3P2P/p2p3R/P5P1/2p2PB1/R5K1 b - - 0 31",
        tag="QUEEN SACRIFICE",
        prompt="Position after 31. Qxh7+!",
        key_move="31. Qxh7+! (1-0)",
        search_p1="Bobby Fischer",
        search_p2="Myagmarsuren",
        search_year=1967,
    ),
    Study(
        number=22,
        title="Reykjavik, Game 6",
        attribution="Bobby Fischer vs. Boris Spassky · Reykjavik, 1972",
        fen="1r3n1k/r3q1p1/4p2p/p1p1PP2/2Bp4/1P5Q/P5PP/2R2RK1 b - - 0 26",
        tag="CLASSIC ATTACK",
        prompt="Position after 26. f5!",
        key_move="26. f5! exf5 27. Rxf5",
        search_p1="Bobby Fischer",
        search_p2="Boris Spassky",
        search_year=1972,
    ),
    Study(
        number=23,
        title="The Octopus Knight",
        attribution="Karpov vs. Garry Kasparov · Moscow, 1985",
        fen="r2qr1k1/5ppp/p4n2/1pbP1bB1/8/N1Nn1B2/PP1Q1PPP/3R1RK1 w - - 2 17",
        tag="OUTPOST",
        prompt="Position after 16... Nd3!",
        key_move="16... Nd3! (0-1)",
        chess_com_id=369176,
    ),
    Study(
        number=24,
        title="Short's King March",
        attribution="Nigel Short vs. Jan Timman · Tilburg, 1991",
        fen="2b1rrk1/2pR1p2/1pq1pQp1/p3P1Kp/P1PR3P/5N2/2P2PP1/8 b - - 7 34",
        tag="KING MARCH",
        prompt="Final position · 34. Kg5!",
        key_move="31. Kh2–Kg3–Kf4–Kg5! (1-0)",
        search_p1="Nigel Short",
        search_p2="Jan Timman",
        search_year=1991,
    ),
    Study(
        number=25,
        title="Deep Blue vs. Kasparov",
        attribution="IBM Deep Blue vs. Kasparov · New York, 1997",
        fen="r1bqkb1r/pp1n1pp1/2p1Nn1p/8/3P4/3B1N2/PPP2PPP/R1BQK2R b KQkq - 0 8",
        tag="AI MILESTONE",
        prompt="Position after 8. Nxe6!",
        key_move="8. Nxe6! (1-0)",
        search_p1="Deep Blue",
        search_p2="Garry Kasparov",
        search_year=1997,
    ),
    Study(
        number=26,
        title="Kasparov's Immortal",
        attribution="Kasparov vs. Veselin Topalov · Wijk aan Zee, 1999",
        fen="b2r3r/k4p1p/p2q1np1/NppP4/3R1Q2/P4PPB/1PP4P/1K2R3 b - - 0 24",
        tag="ROOK SACRIFICE",
        prompt="Position after 24. Rxd4!!",
        key_move="24. Rxd4!! cxd4 25. Re7+",
        chess_com_id=969971,
    ),
    Study(
        number=27,
        title="Polgar's Historic Win",
        attribution="Judit Polgar vs. Garry Kasparov · Moscow, 2002",
        fen="1k3r2/p1RR2p1/1p6/2p2P2/2P5/4K3/PP3P1r/8 b - - 7 39",
        tag="SEVENTH RANK",
        prompt="Position after 39. Rcc7!",
        key_move="39. Rcc7! (1-0)",
        search_p1="Judit Polgar",
        search_p2="Garry Kasparov",
        search_year=2002,
    ),
    Study(
        number=28,
        title="Anand's Immortal",
        attribution="Levon Aronian vs. Viswanathan Anand · Wijk aan Zee, 2013",
        fen="2rq1rk1/pb1n1ppN/4p3/1pb5/3P1Pn1/P1N5/1PQ1B1PP/R1B2RK1 b - - 0 16",
        tag="BRILLIANCY",
        prompt="Black to move · Launch the attack",
        key_move="16... Nde5!!",
        search_p1="Levon Aronian",
        search_p2="Viswanathan Anand",
        search_year=2013,
    ),
    Study(
        number=29,
        title="World Championship Finale",
        attribution="Magnus Carlsen vs. Sergey Karjakin · New York, 2016",
        fen="2R5/4bppk/1p1p4/5R1P/4PQ2/5P2/r4q1P/7K w - - 5 50",
        tag="MATE IN 2",
        prompt="White to move · Mate in 2",
        key_move="50. Qh6+!! Kxh6 51. Rh8#",
        search_p1="Magnus Carlsen",
        search_p2="Sergey Karjakin",
        search_year=2016,
    ),
    Study(
        number=30,
        title="AlphaZero vs. Stockfish",
        attribution="AlphaZero vs. Stockfish 8 · DeepMind, 2017",
        fen="r1q1rbk1/p2pnpnp/1pb2Rp1/2p1P3/5BQ1/4NNPP/PP3PB1/R5K1 b - - 6 22",
        tag="AI ZUGZWANG",
        prompt="Position after 22. Rf6!",
        key_move="22. Rf6! (1-0)",
        search_p1="AlphaZero",
        search_p2="Stockfish",
        search_year=2017,
    ),
]

# 29 curated quotes across Chess, Computer Science, and Strategy/Technology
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


def render_study_svg(study: Study, quote: Quote, p: PuzzlePalette) -> str:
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

    board = parse_fen_board(study.fen)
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
    col_w = 456

    pill_w = max(106, int(len(study.tag) * 7.4 + 26))
    pill_x = col_w - pill_w
    pill_cx = pill_x + pill_w / 2.0

    prompt_w = min(col_w, max(246, int(len(study.prompt) * 8.1 + 48)))
    is_black_move = study.prompt.startswith("Black") or (
        not study.prompt.startswith("White") and study.fen.split()[1] == "b"
    )
    dot_fill = p.black_fill if is_black_move else p.white_fill
    dot_stroke = p.black_stroke if is_black_move else p.white_stroke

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
      font-size: 26px;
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
      font-size: 12.5px;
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
    <text x="0" y="56" class="kicker">DAILY STUDY  ·  NO. {study.number:02d}</text>
    <rect x="{pill_x}" y="42" width="{pill_w}" height="22" rx="11"
          fill="{p.pill_bg}" stroke="{p.accent}" stroke-width="0.8" />
    <text x="{pill_cx:.1f}" y="56.5" text-anchor="middle" class="pill-text">{html.escape(study.tag)}</text>

    <line x1="0" y1="76" x2="48" y2="76" stroke="url(#accent-{p.name})" stroke-width="2" stroke-linecap="round" />

    <text x="0" y="120" class="title">{html.escape(study.title)}</text>
    <text x="0" y="146" class="attr">{html.escape(study.attribution)}</text>

    <rect x="0" y="170" width="{prompt_w}" height="34" rx="6"
          fill="{p.pill_bg}" opacity="0.55" stroke="{p.divider}" stroke-width="1" />
    <circle cx="16" cy="187" r="4" fill="{dot_fill}" stroke="{dot_stroke}" stroke-width="1.1" />
    <text x="29" y="191.5" class="prompt">{html.escape(study.prompt)}</text>

    <line x1="0" y1="226" x2="{col_w}" y2="226" stroke="{p.divider}" stroke-width="1" />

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
        help="Optional 0-based study index (defaults to rotating daily by date).",
    )
    parser.add_argument(
        "--quote-index",
        type=int,
        default=None,
        help="Optional 0-based quote index (defaults to rotating daily by date).",
    )
    parser.add_argument(
        "--random",
        action="store_true",
        help="Pick a random study and quote different from the currently rendered SVG.",
    )
    return parser.parse_args()


def _current_displayed_state(svg_path: Path) -> tuple[int | None, str | None]:
    if not svg_path.exists():
        return None, None
    content = svg_path.read_text(encoding="utf-8")
    study_match = re.search(r"DAILY STUDY\s+·\s+NO\.\s+(\d+)", content)
    author_match = re.search(r'class="quote-author">—\s*([^<]+)</text>', content)
    current_num = int(study_match.group(1)) if study_match else None
    current_author = html.unescape(author_match.group(1)).strip() if author_match else None
    return current_num, current_author


def main() -> None:
    args = parse_args()
    out_dir = Path("assets")
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.random:
        current_num, current_author = _current_displayed_state(out_dir / "puzzle-dark.svg")
        study_candidates = [i for i, s in enumerate(STUDIES) if s.number != current_num] or list(range(len(STUDIES)))
        quote_candidates = [i for i, q in enumerate(QUOTES) if q.author != current_author] or list(range(len(QUOTES)))
        s_idx = args.puzzle_index if args.puzzle_index is not None else random.choice(study_candidates)
        q_idx = args.quote_index if args.quote_index is not None else random.choice(quote_candidates)
    else:
        ordinal = date.today().toordinal()
        s_idx = args.puzzle_index if args.puzzle_index is not None else ordinal % len(STUDIES)
        q_idx = args.quote_index if args.quote_index is not None else ordinal % len(QUOTES)

    study = STUDIES[s_idx % len(STUDIES)]
    quote = QUOTES[q_idx % len(QUOTES)]

    for palette in (DARK, LIGHT):
        target = out_dir / f"puzzle-{palette.name}.svg"
        target.write_text(render_study_svg(study, quote, palette), encoding="utf-8")

    readme_html = (
        '<p align="center">\n'
        f'  <a href="{html.escape(study.chess_com_url, quote=True)}" title="View {html.escape(study.title, quote=True)} on Chess.com">\n'
        '    <picture>\n'
        '      <source media="(prefers-color-scheme: dark)" srcset="./assets/puzzle-dark.svg" />\n'
        '      <source media="(prefers-color-scheme: light)" srcset="./assets/puzzle-light.svg" />\n'
        f'      <img src="./assets/puzzle-dark.svg" alt="Daily Classic Chess Study — {html.escape(study.title, quote=True)}" />\n'
        '    </picture>\n'
        '  </a>\n'
        '</p>\n'
    )
    Path("README.md").write_text(readme_html, encoding="utf-8")


if __name__ == "__main__":
    main()
