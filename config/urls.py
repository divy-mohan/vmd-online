"""Root URL configuration for VMD Global Digital Agency & Workspace."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.conf import settings
from django.urls import include, path, re_path
from django.views.static import serve
from apps.core import views as core_views

urlpatterns = [
    path("malik/", admin.site.urls),
    path("healthz/", core_views.healthz, name="healthz"),
    path("readyz/", core_views.readyz, name="readyz"),
    path("robots.txt", core_views.robots_txt, name="robots_txt"),
    path("sitemap.xml", core_views.sitemap_xml, name="sitemap_xml"),
    path("accounts/", include("apps.accounts.urls")),
    path("workspace/", include("apps.workspace.urls")),
    path("portal/", include("apps.workspace.portal_urls")),
    path("gateway/workspace/", core_views.workspace_gateway, name="workspace_gateway"),
    path("gateway/portal/", core_views.client_portal_gateway, name="client_portal_gateway"),
    path("", include("apps.marketing.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = "apps.core.views.error_403"
handler404 = "apps.core.views.error_404"
handler500 = "apps.core.views.error_500"

urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
