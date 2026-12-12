from django.urls import path
from . import views

urlpatterns = [
    path("", views.crm_pipeline_view, name="crm_pipeline"),
    path("convert/<uuid:enquiry_id>/", views.convert_enquiry_to_lead, name="crm_convert_enquiry"),
    path("stage/<uuid:lead_id>/", views.update_lead_stage, name="crm_update_stage"),
    path("quotations/", views.quotations_view, name="crm_quotations"),
]
