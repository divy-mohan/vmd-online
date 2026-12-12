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
]
