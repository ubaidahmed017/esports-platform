"""Views: browse tournaments, register a player, view live standings."""

from django.contrib import messages
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from .models import Player, Registration, Tournament
from .ranking import leaderboard


def tournament_list(request):
    tournaments = Tournament.objects.select_related("game").all()
    return render(request, "tournaments/tournament_list.html",
                  {"tournaments": tournaments})


def tournament_detail(request, pk):
    tournament = get_object_or_404(
        Tournament.objects.select_related("game"), pk=pk)
    registrations = tournament.registrations.select_related("player")
    return render(request, "tournaments/tournament_detail.html", {
        "tournament": tournament,
        "registrations": registrations,
        "standings": leaderboard(tournament),
    })


def register(request, pk):
    """Register a player by handle. Enforces capacity and no duplicates."""
    tournament = get_object_or_404(Tournament, pk=pk)
    if request.method != "POST":
        return redirect("tournament_detail", pk=pk)

    handle = (request.POST.get("handle") or "").strip()
    if not handle:
        messages.error(request, "Please enter a player handle.")
        return redirect("tournament_detail", pk=pk)

    if tournament.status != Tournament.Status.OPEN:
        messages.error(request, "Registration is closed for this tournament.")
        return redirect("tournament_detail", pk=pk)

    if tournament.is_full:
        messages.error(request, "This tournament is full.")
        return redirect("tournament_detail", pk=pk)

    player, _ = Player.objects.get_or_create(handle=handle)
    try:
        Registration.objects.create(tournament=tournament, player=player)
        messages.success(request, f"{handle} registered successfully.")
    except IntegrityError:
        messages.error(request, f"{handle} is already registered.")
    return redirect("tournament_detail", pk=pk)


def leaderboard_view(request, pk):
    tournament = get_object_or_404(Tournament, pk=pk)
    return render(request, "tournaments/leaderboard.html", {
        "tournament": tournament,
        "standings": leaderboard(tournament),
    })
