from django.urls import path
from .views import LeadListView, TriggerHuntView


urlpatterns = [
    path("leads/", LeadListView.as_view(), name="lead-list"),
    path("leads/hunt/", TriggerHuntView.as_view(), name="lead-hunt"),
]