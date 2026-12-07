from io import BytesIO
from uuid import uuid4

from django.conf import settings
from django.contrib.auth.models import (
    AbstractBaseUser,
    PermissionsMixin,
)
from django.core.files.base import ContentFile
from django.db import models
from django.db.models.functions import Lower
from PIL import Image, ImageDraw, ImageFont

from team_finder import constants

from .managers import UserManager


class Skill(models.Model):
    name = models.CharField("Название", max_length=constants.SKILL_NAME_MAX_LENGTH, unique=True)

    class Meta:
        verbose_name = "навык"
        verbose_name_plural = "навыки"
        ordering = ("name",)
        constraints = [models.UniqueConstraint(Lower("name"), name="unique_skill_name_ci")]

    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("Email", unique=True)
    name = models.CharField("Имя", max_length=constants.USER_NAME_MAX_LENGTH)
    surname = models.CharField("Фамилия", max_length=constants.USER_NAME_MAX_LENGTH)
    avatar = models.ImageField("Аватар", upload_to="avatars/")
    phone = models.CharField(
        "Телефон", max_length=constants.PHONE_MAX_LENGTH, null=True, unique=True
    )
    github_url = models.URLField("GitHub", blank=True)
    about = models.TextField("О себе", max_length=constants.ABOUT_MAX_LENGTH, blank=True)
    skills = models.ManyToManyField(Skill, verbose_name="Навыки", blank=True)
    favorites = models.ManyToManyField(
        "projects.Project",
        verbose_name="Избранные проекты",
        related_name="interested_users",
        blank=True,
    )
    is_active = models.BooleanField("Активен", default=True)
    is_staff = models.BooleanField("Доступ к администрированию", default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]
    objects = UserManager()

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        if not self.avatar:
            image = Image.new(
                "RGB", (constants.AVATAR_SIZE, constants.AVATAR_SIZE), constants.AVATAR_BACKGROUND
            )
            font = ImageFont.truetype(
                str(settings.BASE_DIR / "static/fonts/Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"),
                constants.AVATAR_SIZE // 2,
            )
            ImageDraw.Draw(image).text(
                (image.width // 2, image.height // 2),
                self.name[:1].upper(),
                font=font,
                anchor="mm",
                fill=constants.AVATAR_FOREGROUND,
            )
            stream = BytesIO()
            image.save(stream, format="PNG")
            self.avatar.save(f"{uuid4().hex}.png", ContentFile(stream.getvalue()), save=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} {self.surname}"
