from django.urls import include, path
from . import views

urlpatterns = [
    path("", views.workspace_home, name="workspace_home"),
    path("crm/", include("apps.crm.urls")),
    path("projects/", views.projects_view, name="workspace_projects"),
    path("projects/<uuid:project_id>/revision/", views.increment_revision, name="workspace_increment_revision"),
    path("finance/", views.finance_view, name="workspace_finance"),
    path("finance/<uuid:invoice_id>/paid/", views.mark_invoice_paid, name="workspace_mark_paid"),
    path("support/", views.support_desk_view, name="workspace_support"),
    path("offers/", views.offers_list_view, name="workspace_offers"),
    path("offers/mark-seen/<uuid:app_id>/", views.mark_app_seen_api, name="workspace_mark_app_seen"),
    path("offers/create/<uuid:application_id>/", views.offer_create_view, name="workspace_offer_create"),
    path("offers/<uuid:offer_id>/", views.offer_edit_send_view, name="workspace_offer_edit"),
    path("team/", views.team_view, name="workspace_team"),
    path("targets/", views.targets_view, name="workspace_targets"),
    path("password/", views.change_password_view, name="workspace_password"),
    path("logs/", views.activity_logs_view, name="workspace_logs"),
    path("team/check-username/", views.check_username_api, name="workspace_check_username"),
    path("profile/", views.profile_view, name="workspace_profile"),
    path("discussions/", views.discussions_view, name="workspace_discussions"),
    path("playbooks/", views.playbooks_view, name="workspace_playbooks"),
    path("playbooks/<slug:slug>/", views.playbooks_view, name="workspace_playbook_detail"),
]
