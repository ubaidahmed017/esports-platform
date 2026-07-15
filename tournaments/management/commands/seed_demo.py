"""
Populate the database with a small demo tournament so you can click around
immediately:  python manage.py seed_demo
"""

from django.core.management.base import BaseCommand

from tournaments.models import Game, Match, Player, Registration, Tournament


class Command(BaseCommand):
    help = "Create a demo game, tournament, players and a few match results."

    def handle(self, *args, **options):
        game, _ = Game.objects.get_or_create(name="Valorant", slug="valorant")
        t, _ = Tournament.objects.get_or_create(
            name="Demo Winter Cup", game=game,
            defaults={"max_players": 8, "status": Tournament.Status.LIVE})

        handles = ["shroud", "tenz", "aspas", "derke"]
        players = {h: Player.objects.get_or_create(handle=h)[0] for h in handles}
        for p in players.values():
            Registration.objects.get_or_create(tournament=t, player=p)

        results = [("shroud", "tenz", "shroud"),
                   ("aspas", "derke", "aspas"),
                   ("shroud", "aspas", "shroud"),
                   ("tenz", "derke", "tenz")]
        for a, b, w in results:
            Match.objects.get_or_create(
                tournament=t, player1=players[a], player2=players[b],
                defaults={"winner": players[w]})

        self.stdout.write(self.style.SUCCESS(
            f"Seeded '{t.name}' with {len(handles)} players. Run the server and visit /"))
