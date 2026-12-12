from datetime import datetime
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from apps.core.models import BrandTheme, CountryConfig
from apps.marketing.models import ServiceDivision


class CoreInfrastructureTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_vmd_data")

    def test_seed_idempotency(self):
        call_command("seed_vmd_data")
        self.assertEqual(ServiceDivision.objects.count(), 6)
        self.assertEqual(CountryConfig.objects.count(), 3)

    def test_health_and_seo_endpoints(self):
        client = Client()
        self.assertEqual(client.get("/healthz/").status_code, 200)
        self.assertEqual(client.get("/readyz/").status_code, 200)

        robots = client.get("/robots.txt")
        self.assertEqual(robots.status_code, 200)
        self.assertContains(robots, "Disallow: /malik/")
        self.assertContains(robots, "Disallow: /workspace/")

        sitemap = client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertContains(sitemap, "/services/technology/")
        self.assertContains(sitemap, "/uae/")

    def test_workspace_and_portal_boundaries(self):
        client = Client()
        for path in ("/gateway/workspace/", "/gateway/portal/"):
            resp = client.get(path)
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, str(datetime.now().year))

    def test_brand_theme_updates_css_tokens(self):
        BrandTheme.objects.filter(is_active=True).update(primary_hex="#0F766E")
        from django.core.cache import cache
        cache.delete("vmd:active_theme:v1")
        resp = Client().get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "--vmd-primary: #0F766E;")

    @override_settings(DEBUG=False)
    def test_custom_404_renders(self):
        resp = Client().get("/non-existent-vmd-route-xyz/")
        self.assertEqual(resp.status_code, 404)
        self.assertContains(resp, "Page Not Found", status_code=404)
