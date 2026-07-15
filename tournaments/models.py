"""
Data model for the esports platform.

Games have Tournaments. Players register for a Tournament (capacity-limited and
duplicate-protected). Matches record results between two registered players,
and the Leaderboard is *derived* from those match results (see ranking.py) so
standings can never drift out of sync with what actually happened.
"""

from django.db import models
from django.utils import timezone


class Game(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)

    def __str__(self):
        return self.name


class Player(models.Model):
    handle = models.CharField(max_length=40, unique=True)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.handle


class Tournament(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open for registration"
        LIVE = "live", "In progress"
        DONE = "done", "Completed"

    name = models.CharField(max_length=120)
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="tournaments")
    start_date = models.DateField(default=timezone.now)
    max_players = models.PositiveIntegerField(default=16)
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.OPEN)
    players = models.ManyToManyField(Player, through="Registration", related_name="tournaments")

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return self.name

    @property
    def slots_left(self) -> int:
        return self.max_players - self.registrations.count()

    @property
    def is_full(self) -> bool:
        return self.slots_left <= 0


class Registration(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name="registrations")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="registrations")
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # A player can only register once per tournament — enforced at the DB level.
        unique_together = ("tournament", "player")
        ordering = ["registered_at"]

    def __str__(self):
        return f"{self.player} @ {self.tournament}"


class Match(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name="matches")
    round_no = models.PositiveIntegerField(default=1)
    player1 = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="matches_as_p1")
    player2 = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="matches_as_p2")
    winner = models.ForeignKey(Player, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name="matches_won")
    played_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["round_no", "played_at"]

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.player1_id == self.player2_id:
            raise ValidationError("A match must be between two different players.")
        if self.winner_id and self.winner_id not in (self.player1_id, self.player2_id):
            raise ValidationError("Winner must be one of the two players.")

    def __str__(self):
        return f"R{self.round_no}: {self.player1} vs {self.player2}"
