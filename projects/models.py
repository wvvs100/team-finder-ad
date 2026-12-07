from django.conf import settings
from django.db import models

from team_finder import constants


class Project(models.Model):
    name = models.CharField("Название проекта", max_length=constants.PROJECT_NAME_MAX_LENGTH)
    description = models.TextField("Описание проекта", blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Автор",
        on_delete=models.CASCADE,
        related_name="owned_projects",
    )
    created_at = models.DateTimeField("Дата публикации", auto_now_add=True, db_index=True)
    github_url = models.URLField("Ссылка на GitHub репозиторий", blank=True)
    status = models.CharField(
        "Статус",
        max_length=constants.PROJECT_STATUS_MAX_LENGTH,
        choices=[(constants.PROJECT_OPEN, "Открыт"), (constants.PROJECT_CLOSED, "Закрыт")],
        default=constants.PROJECT_OPEN,
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        verbose_name="Участники",
        related_name="participated_projects",
        blank=True,
    )
    skills = models.ManyToManyField("users.Skill", verbose_name="Необходимые навыки", blank=True)

    class Meta:
        verbose_name = "проект"
        verbose_name_plural = "проекты"
        ordering = ("-created_at", "-pk")

    @property
    def is_open(self):
        return self.status == constants.PROJECT_OPEN

    def __str__(self):
        return self.name
