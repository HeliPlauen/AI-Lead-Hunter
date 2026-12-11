from rest_framework import serializers
from .models import Lead


class LeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = [
            "id",
            "company_name",
            "job_title",
            "location",
            "source_url",
            "ai_score",
            "pain_point",
            "automation_idea",
            "generated_pitch",
            "status",
            "created_at",
        ]
