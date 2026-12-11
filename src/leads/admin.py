from django.contrib import admin
from .models import Lead


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("ai_score", "company_name", "job_title", "status", "created_at")
    list_filter = ("status", "ai_score")
    search_fields = ("company_name", "job_title", "pain_point")
    readonly_fields = ("created_at",)
