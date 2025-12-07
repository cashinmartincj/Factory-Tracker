from django.urls import path
from backend.views.views_jigs import JigsStatsView
from backend.views.views_howick import HowickStatsView


urlpatterns = [
    path("howick_area/stats/<str:stat_type>/", HowickStatsView.as_view(), name="stat_type"),
    path("jigs_area/stats/<str:stat_type>/", JigsStatsView.as_view(), name="stat_type"),
]
