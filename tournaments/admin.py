from django.contrib import admin

from .models import Game, Match, Player, Registration, Tournament


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class RegistrationInline(admin.TabularInline):
    model = Registration
    extra = 0


@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ("name", "game", "start_date", "status", "slots_left")
    list_filter = ("status", "game")
    inlines = [RegistrationInline]


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("handle", "email", "created_at")
    search_fields = ("handle",)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("tournament", "round_no", "player1", "player2", "winner")
    list_filter = ("tournament", "round_no")
