from django.db import models


class Lead(models.Model):

    class Status(models.TextChoices):
        NEW = "new", "New"
        QUALIFIED = "qualified", "Qualified (Hot)"
        REJECTED = "rejected", "Rejected (Low Fit)"
        SENT = "sent", "Sent to CRM / n8n"

    external_id = models.CharField(max_length=255, unique=True, db_index=True)
    company_name = models.CharField(max_length=255)
    job_title = models.CharField(max_length=255)
    source_url = models.URLField(max_length=500)
    location = models.CharField(max_length=255, blank=True)
    raw_description = models.TextField()

    # Поля, які заповнює Gemini AI
    ai_score = models.PositiveSmallIntegerField(default=0, help_text="Оцінка від 1 до 10")
    pain_point = models.TextField(blank=True, help_text="Головний біль бізнесу, який можна автоматизувати")
    automation_idea = models.TextField(blank=True, help_text="Конкретна ідея AI/n8n рішення")
    generated_pitch = models.TextField(blank=True, help_text="Персоналізований лист-офер")

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        ordering = ["-ai_score", "-created_at"]


    def __str__(self):
        return f"[{self.ai_score}/10] {self.company_name} — {self.job_title}"

