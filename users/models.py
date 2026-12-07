from io import BytesIO
from uuid import uuid4

from django.conf import settings
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.core.files.base import ContentFile
from django.db import models
from django.db.models.functions import Lower
from PIL import Image, ImageDraw, ImageFont


class Skill(models.Model):
    name = models.CharField("Название", max_length=80, unique=True)

    class Meta:
        ordering = ("name",)
        constraints = [models.UniqueConstraint(Lower("name"), name="unique_skill_name_ci")]

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **fields):
        if not email:
            raise ValueError("Укажите email")
        user = self.model(email=email.strip().lower(), **fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **fields):
        fields.setdefault("is_staff", True)
        fields.setdefault("is_superuser", True)
        if not fields["is_staff"] or not fields["is_superuser"]:
            raise ValueError("Суперпользователю нужны права администратора")
        return self.create_user(email, password, **fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("Email", unique=True)
    name = models.CharField("Имя", max_length=124)
    surname = models.CharField("Фамилия", max_length=124)
    avatar = models.ImageField("Аватар", upload_to="avatars/")
    phone = models.CharField("Телефон", max_length=12, null=True, unique=True)
    github_url = models.URLField("GitHub", blank=True)
    about = models.TextField("О себе", max_length=256, blank=True)
    skills = models.ManyToManyField(Skill, blank=True)
    favorites = models.ManyToManyField(
        "projects.Project", related_name="interested_users", blank=True
    )
    is_active = models.BooleanField("Активен", default=True)
    is_staff = models.BooleanField("Доступ к администрированию", default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]
    objects = UserManager()

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        if not self.avatar:
            image = Image.new("RGB", (144, 144), "#e2e8f0")
            font = ImageFont.truetype(
                str(settings.BASE_DIR / "static/fonts/Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"),
                72,
            )
            ImageDraw.Draw(image).text(
                (72, 72), self.name[:1].upper(), font=font, anchor="mm", fill="#334155"
            )
            stream = BytesIO()
            image.save(stream, format="PNG")
            self.avatar.save(f"{uuid4().hex}.png", ContentFile(stream.getvalue()), save=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} {self.surname}"
