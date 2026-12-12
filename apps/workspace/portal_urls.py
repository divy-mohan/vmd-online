from django.urls import path
from . import views

urlpatterns = [
    path("", views.portal_home, name="portal_home"),
    path("milestones/<uuid:milestone_id>/approve/", views.portal_approve_milestone, name="portal_approve_milestone"),
    path("tickets/create/", views.portal_create_ticket, name="portal_create_ticket"),
]
