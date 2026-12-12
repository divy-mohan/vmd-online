from decimal import Decimal
from django.test import Client, TestCase
from apps.accounts.models import User, UserRole
from apps.crm.models import ClientOrganization, CrmLead, Quotation
from apps.marketing.models import ConsultationEnquiry
from apps.workspace.models import Invoice, Project, ProjectMilestone, SupportTicket


class WorkspaceAndPortalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.sales_user = User.objects.create_user(
            username="sales_uae", password="pw", role=UserRole.SALES_MANAGER, country_iso="AE"
        )
        cls.finance_user = User.objects.create_user(
            username="finance_mgr", password="pw", role=UserRole.FINANCE_MANAGER
        )
        cls.dev_user = User.objects.create_user(
            username="dev_lead", password="pw", role=UserRole.DEVELOPER
        )
        cls.client_a_user = User.objects.create_user(
            username="client_a", password="pw", role=UserRole.CLIENT_ADMIN
        )
        cls.client_b_user = User.objects.create_user(
            username="client_b", password="pw", role=UserRole.CLIENT_ADMIN
        )
        cls.org_a = ClientOrganization.objects.create(
            name="Acme Dubai", country_iso="AE", primary_email="ceo@acme.ae", portal_user=cls.client_a_user
        )
        cls.org_b = ClientOrganization.objects.create(
            name="Beta US", country_iso="US", primary_email="ops@beta.us", portal_user=cls.client_b_user
        )
        cls.proj_a = Project.objects.create(
            code="VMD-PRJ-001", title="Acme Portal", organization=cls.org_a, manager=cls.dev_user
        )
        cls.ms_a = ProjectMilestone.objects.create(
            project=cls.proj_a,
            title="Staging Signoff",
            amount=Decimal("5000.00"),
            currency_code="AED",
            status=ProjectMilestone.Status.IN_REVIEW,
        )

    def test_unauthenticated_redirects(self):
        c = Client()
        self.assertEqual(c.get("/workspace/").status_code, 302)
        self.assertEqual(c.get("/portal/").status_code, 302)

    def test_rbac_isolation_between_staff_and_clients(self):
        c = Client()
        c.force_login(self.client_a_user)
        self.assertEqual(c.get("/workspace/").status_code, 403)
        self.assertEqual(c.get("/workspace/crm/").status_code, 403)
        self.assertEqual(c.get("/portal/").status_code, 200)

        c.force_login(self.dev_user)
        self.assertEqual(c.get("/workspace/").status_code, 200)
        self.assertEqual(c.get("/workspace/finance/").status_code, 403)

    def test_crm_enquiry_conversion_and_quotation(self):
        enq = ConsultationEnquiry.objects.create(
            full_name="Omar",
            company_name="Dubai Media",
            email="omar@dubaimedia.ae",
            country_interest="AE",
            phone_number="501234567",
            message="White-label pod",
        )
        c = Client()
        c.force_login(self.sales_user)
        resp = c.post(f"/workspace/crm/convert/{enq.id}/")
        self.assertEqual(resp.status_code, 302)
        lead = CrmLead.objects.get(source_enquiry=enq)
        self.assertEqual(lead.currency_code, "AED")

        q_resp = c.post(
            "/workspace/crm/quotations/",
            data={
                "lead": str(lead.id),
                "title": "White-Label Pod Q1",
                "currency_code": "AED",
                "subtotal": "8500.00",
                "discount_amount": "500.00",
                "tax_amount": "0.00",
                "milestone_split": "Monthly Advance",
            },
        )
        self.assertEqual(q_resp.status_code, 302)
        quote = Quotation.objects.get(lead=lead)
        self.assertEqual(quote.total_amount, Decimal("8000.00"))
        self.assertTrue(quote.quote_number.startswith("VMDO/QUO/"))

    def test_finance_invoice_and_portal_tenant_isolation(self):
        c = Client()
        c.force_login(self.finance_user)
        c.post(
            "/workspace/finance/",
            data={"organization_id": str(self.org_a.id), "currency_code": "AED", "amount": "5000.00"},
        )
        inv = Invoice.objects.get(organization=self.org_a)
        c.post(f"/workspace/finance/{inv.id}/paid/")
        inv.refresh_from_db()
        self.assertEqual(inv.status, Invoice.Status.PAID)

        # Client B cannot approve Client A's milestone
        c.force_login(self.client_b_user)
        self.assertEqual(c.post(f"/portal/milestones/{self.ms_a.id}/approve/").status_code, 403)

        # Client A can approve their own milestone and open a ticket
        c.force_login(self.client_a_user)
        self.assertEqual(c.post(f"/portal/milestones/{self.ms_a.id}/approve/").status_code, 302)
        self.ms_a.refresh_from_db()
        self.assertEqual(self.ms_a.status, ProjectMilestone.Status.APPROVED)

        c.post(
            "/portal/tickets/create/",
            data={"organization_id": str(self.org_a.id), "subject": "SSL Check", "description": "Verify cert"},
        )
        self.assertEqual(SupportTicket.objects.filter(organization=self.org_a).count(), 1)
