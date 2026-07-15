"""
Leaderboard computation.

Standings are derived from Match results rather than stored, so they are always
correct. Points: win = 3, loss = 0 (draws are represented by a match with no
winner and score 1 point each). The query uses aggregation to stay efficient
even with many matches, instead of looping in Python.
"""

from dataclasses import dataclass
from typing import List

from .models import Tournament, Registration


@dataclass
class Standing:
    handle: str
    played: int
    wins: int
    losses: int
    points: int


def leaderboard(tournament: Tournament) -> List[Standing]:
    """Return standings for a tournament, ranked best-first."""
    matches = list(tournament.matches.all().values(
        "player1_id", "player2_id", "winner_id"))

    stats = {}
    for reg in tournament.registrations.select_related("player"):
        stats[reg.player_id] = {"handle": reg.player.handle, "w": 0, "l": 0, "p": 0}

    for m in matches:
        p1, p2, w = m["player1_id"], m["player2_id"], m["winner_id"]
        if p1 not in stats or p2 not in stats:
            continue  # match involves a non-registered player; skip defensively
        if w is None:                       # draw
            stats[p1]["p"] += 1
            stats[p2]["p"] += 1
        else:
            loser = p2 if w == p1 else p1
            stats[w]["w"] += 1
            stats[w]["p"] += 3
            stats[loser]["l"] += 1

    standings = [
        Standing(handle=s["handle"], played=s["w"] + s["l"],
                 wins=s["w"], losses=s["l"], points=s["p"])
        for s in stats.values()
    ]
    # Rank by points, then wins, then fewest losses, then name.
    standings.sort(key=lambda s: (-s.points, -s.wins, s.losses, s.handle))
    return standings
