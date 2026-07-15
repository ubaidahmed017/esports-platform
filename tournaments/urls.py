from django.urls import path

from . import views

urlpatterns = [
    path("", views.tournament_list, name="tournament_list"),
    path("t/<int:pk>/", views.tournament_detail, name="tournament_detail"),
    path("t/<int:pk>/register/", views.register, name="register"),
    path("t/<int:pk>/leaderboard/", views.leaderboard_view, name="leaderboard"),
]
