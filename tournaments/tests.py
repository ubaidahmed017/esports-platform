"""Tests for registration rules and leaderboard computation."""

from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

from .models import Game, Match, Player, Registration, Tournament
from .ranking import leaderboard


class RegistrationTests(TestCase):
    def setUp(self):
        self.game = Game.objects.create(name="Valorant", slug="valorant")
        self.t = Tournament.objects.create(name="Winter Cup", game=self.game, max_players=2)

    def test_duplicate_registration_blocked(self):
        p = Player.objects.create(handle="ace")
        Registration.objects.create(tournament=self.t, player=p)
        with self.assertRaises(IntegrityError):
            Registration.objects.create(tournament=self.t, player=p)

    def test_slots_left_and_full(self):
        self.assertEqual(self.t.slots_left, 2)
        Registration.objects.create(tournament=self.t, player=Player.objects.create(handle="a"))
        Registration.objects.create(tournament=self.t, player=Player.objects.create(handle="b"))
        self.assertTrue(self.t.is_full)


class LeaderboardTests(TestCase):
    def setUp(self):
        self.game = Game.objects.create(name="CS2", slug="cs2")
        self.t = Tournament.objects.create(name="Masters", game=self.game, max_players=8)
        self.p = {h: Player.objects.create(handle=h) for h in ("alpha", "bravo", "charlie")}
        for pl in self.p.values():
            Registration.objects.create(tournament=self.t, player=pl)

    def _match(self, a, b, winner):
        return Match.objects.create(
            tournament=self.t, player1=self.p[a], player2=self.p[b],
            winner=self.p[winner] if winner else None, played_at=timezone.now())

    def test_points_and_order(self):
        # alpha beats bravo and charlie; bravo beats charlie.
        self._match("alpha", "bravo", "alpha")
        self._match("alpha", "charlie", "alpha")
        self._match("bravo", "charlie", "bravo")

        board = leaderboard(self.t)
        self.assertEqual([s.handle for s in board], ["alpha", "bravo", "charlie"])
        self.assertEqual(board[0].points, 6)   # 2 wins * 3
        self.assertEqual(board[0].wins, 2)
        self.assertEqual(board[2].losses, 2)   # charlie lost both

    def test_draw_awards_one_point_each(self):
        self._match("alpha", "bravo", None)   # draw
        board = {s.handle: s for s in leaderboard(self.t)}
        self.assertEqual(board["alpha"].points, 1)
        self.assertEqual(board["bravo"].points, 1)
