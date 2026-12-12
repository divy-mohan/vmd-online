from datetime import datetime
from django.core.management import call_command
from django.test import Client, TestCase
from apps.core.models import SystemAuditLog
from apps.marketing.forms import ConsultationEnquiryForm
from apps.marketing.models import CareerApplication, ConsultationEnquiry, InsightArticle, PortfolioProject, ServiceDivision


class PublicMarketingSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_vmd_data")

    def test_all_public_routes_render_with_seo_and_semantics(self):
        client = Client()
        routes = [
            "/",
            "/about/",
            "/services/",
            "/partnerships/white-label/",
            "/dedicated-teams/",
            "/solutions/startups/",
            "/solutions/sme/",
            "/industries/",
            "/uae/",
            "/usa/",
            "/india/",
            "/work/",
            "/case-studies/",
            "/pricing/",
            "/insights/",
            "/contact/",
            "/book-consultation/",
            "/careers/",
            "/thank-you/",
            "/privacy/",
            "/terms/",
            "/refund/",
        ]
        for div in ServiceDivision.objects.filter(is_published=True):
            routes.append(f"/services/{div.slug}/")
        for proj in PortfolioProject.objects.filter(is_published=True):
            routes.append(f"/work/{proj.slug}/")
        for post in InsightArticle.objects.filter(is_published=True):
            routes.append(f"/insights/{post.slug}/")

        seen_titles = set()
        year_str = str(datetime.now().year)
        for path in routes:
            resp = client.get(path)
            self.assertEqual(resp.status_code, 200, msg=f"Failed route: {path}")
            html = resp.content.decode("utf-8")
            self.assertIn("<main", html, msg=f"Missing <main> on {path}")
            self.assertIn("<h1", html, msg=f"Missing <h1> on {path}")
            self.assertIn('name="description"', html, msg=f"Missing meta description on {path}")
            self.assertIn(year_str, html, msg=f"Missing current year on {path}")
            start = html.find("<title>") + 7
            end = html.find("</title>")
            title = html[start:end].strip()
            self.assertTrue(len(title) > 5, msg=f"Empty title on {path}")
            if path != "/case-studies/":
                self.assertNotIn(title, seen_titles, msg=f"Duplicate title '{title}' on {path}")
                seen_titles.add(title)

    def test_legacy_301_redirects(self):
        client = Client()
        legacy = [
            "/about_us",
            "/services/web_design/",
            "/services/graphic_design/",
            "/services/seo_services/",
            "/services/text_to_audio/",
            "/services/audio_editing/",
            "/services/video_editing/",
        ]
        for path in legacy:
            resp = client.get(path, follow=False)
            self.assertEqual(resp.status_code, 301, msg=f"Expected 301 on {path}")

    def test_international_phone_validation(self):
        base = {
            "full_name": "Test Buyer",
            "email": "buyer@example.com",
            "country_interest": "AE",
            "country_dial_code": "+971",
            "buyer_track": ConsultationEnquiry.BuyerTrack.AGENCY_PARTNER,
            "message": "Need white-label Django pod.",
        }
        for valid_phone in ("50 123 4567", "(512) 555-0192", "9506933715"):
            form = ConsultationEnquiryForm(data={**base, "phone_number": valid_phone})
            self.assertTrue(form.is_valid(), msg=f"Rejected valid phone {valid_phone}: {form.errors}")

        bad_form = ConsultationEnquiryForm(data={**base, "phone_number": "12345"})
        self.assertFalse(bad_form.is_valid())

        hp_form = ConsultationEnquiryForm(data={**base, "phone_number": "50 123 4567", "website_hp": "bot-url"})
        self.assertFalse(hp_form.is_valid())

    def test_consultation_api_submission_and_audit_log(self):
        client = Client()
        resp = client.post(
            "/api/v1/consultation/",
            data={
                "full_name": "Tariq Al Mansoor",
                "company_name": "Dubai Growth Studio",
                "email": "tariq@example.ae",
                "country_interest": "AE",
                "country_dial_code": "+971",
                "phone_number": "50 987 6543",
                "buyer_track": ConsultationEnquiry.BuyerTrack.AGENCY_PARTNER,
                "services_interested": ["white_label", "technology"],
                "message": "Looking for NDA Django white-label capacity.",
                "source_page": "/uae/",
            },
        )
        self.assertEqual(resp.status_code, 201)
        self.assertTrue(resp.json()["success"])
        self.assertEqual(ConsultationEnquiry.objects.count(), 1)
        self.assertTrue(SystemAuditLog.objects.filter(action_type="LEAD_CREATED").exists())

    def test_careers_submission(self):
        client = Client()
        resp = client.post(
            "/careers/",
            data={
                "full_name": "Ananya Verma",
                "email": "ananya@example.com",
                "phone_number": "9876543210",
                "country_iso": "IN",
                "role_applied": CareerApplication.RoleChoice.PYTHON_DJANGO_DEV,
                "experience_summary": "3 years Django + PostgreSQL.",
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(CareerApplication.objects.count(), 1)
        self.assertTrue(SystemAuditLog.objects.filter(action_type="CAREER_APPLICATION").exists())
