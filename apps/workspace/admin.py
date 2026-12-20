from django.contrib import admin
from .models import EmployeeLoginRequest, EmployeePayoutDetail, Invoice, OfferLetter, Project, ProjectMilestone, SalesDiscussion, SalesTarget, SupportTicket


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "organization", "status", "revisions_used", "revision_limit", "due_date")
    list_filter = ("status", "division_slug")
    search_fields = ("code", "title")


@admin.register(ProjectMilestone)
class ProjectMilestoneAdmin(admin.ModelAdmin):
    list_display = ("project", "title", "amount", "currency_code", "status", "due_date")
    list_filter = ("status", "currency_code")


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "organization", "currency_code", "amount", "status", "due_date")
    list_filter = ("status", "currency_code")
    search_fields = ("invoice_number",)


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("ticket_number", "organization", "subject", "priority", "status", "created_at")
    list_filter = ("status", "priority")
    search_fields = ("ticket_number", "subject")


@admin.register(EmployeeLoginRequest)
class EmployeeLoginRequestAdmin(admin.ModelAdmin):
    list_display = ("username", "full_name", "email", "designation", "status", "requested_by", "created_at")
    list_filter = ("status", "designation")


admin.site.register(OfferLetter)
admin.site.register(EmployeePayoutDetail)
admin.site.register(SalesTarget)
admin.site.register(SalesDiscussion)
