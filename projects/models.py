from django.conf import settings
from django.db import models


class Project(models.Model):
    name = models.CharField("Название проекта", max_length=200)
    description = models.TextField("Описание проекта", blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_projects"
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    github_url = models.URLField("Ссылка на GitHub репозиторий", blank=True)
    status = models.CharField(
        "Статус", max_length=6, choices=[("open", "Open"), ("closed", "Closed")], default="open"
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="participated_projects", blank=True
    )
    skills = models.ManyToManyField("users.Skill", blank=True)

    class Meta:
        ordering = ("-created_at", "-pk")

    def __str__(self):
        return self.name
