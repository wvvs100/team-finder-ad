from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from .forms import ChangeUserForm, CreateUserForm
from .models import Skill

User = get_user_model()


@admin.register(User)
class TeamFinderUserAdmin(UserAdmin):
    form = ChangeUserForm
    add_form = CreateUserForm
    ordering = ("email",)
    list_display = ("email", "name", "surname", "is_active", "is_staff")
    search_fields = ("email", "name", "surname")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Профиль",
            {
                "fields": (
                    "name",
                    "surname",
                    "avatar",
                    "phone",
                    "about",
                    "github_url",
                    "skills",
                    "favorites",
                )
            },
        ),
        (
            "Доступ",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
    )
    add_fieldsets = ((None, {"fields": ("email", "name", "surname", "password1", "password2")}),)
    filter_horizontal = ("groups", "user_permissions", "skills", "favorites")


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "pk")
    search_fields = ("name",)
    list_filter = ("project__status",)
