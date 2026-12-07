import re
from urllib.parse import urlsplit

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.contrib.auth.password_validation import validate_password

from team_finder.constants import SKILL_NAME_MAX_LENGTH

from .models import Skill

User = get_user_model()


class CreateUserForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = ("email", "name", "surname")


class ChangeUserForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


class GithubForm(forms.ModelForm):
    def clean_github_url(self):
        value = self.cleaned_data["github_url"]
        if value:
            url = urlsplit(value)
            if url.scheme not in ("http", "https") or url.hostname not in (
                "github.com",
                "www.github.com",
            ):
                raise forms.ValidationError("Укажите ссылку на github.com.")
        return value


class EmailForm(forms.ModelForm):
    def clean_email(self):
        return self.cleaned_data["email"].lower()


class RegisterForm(EmailForm):
    password = forms.CharField(label="Пароль", strip=False, widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ("name", "surname", "email", "password")

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(
            password,
            User(**{key: self.cleaned_data.get(key, "") for key in ("name", "surname", "email")}),
        )
        return password

    def save(self):
        return User.objects.create_user(**self.cleaned_data)


class LoginForm(forms.Form):
    email = forms.EmailField(label="Email")
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput, strip=False)


class ProfileForm(EmailForm, GithubForm):
    skill_names = forms.CharField(
        label="Навыки через запятую",
        required=False,
        widget=forms.TextInput(attrs={"list": "skill-options"}),
    )

    class Meta:
        model = User
        fields = ("name", "surname", "email", "avatar", "about", "phone", "github_url")
        widgets = {"avatar": forms.FileInput(), "about": forms.Textarea(attrs={"rows": 3})}

    def clean_phone(self):
        phone = self.cleaned_data["phone"] or ""
        if not re.fullmatch(r"(?:8|\+7)[0-9]{10}", phone):
            raise forms.ValidationError("Введите номер в формате +7XXXXXXXXXX или 8XXXXXXXXXX.")
        return "+7" + phone[-10:]

    def clean_skill_names(self):
        names = [s.strip() for s in self.cleaned_data["skill_names"].split(",") if s.strip()]
        if any(len(name) > SKILL_NAME_MAX_LENGTH for name in names):
            raise forms.ValidationError(
                f"Название навыка должно содержать до {SKILL_NAME_MAX_LENGTH} символов."
            )
        return names

    def save(self):
        user = super().save()
        if "skill_names" in self.data:
            skills = [
                Skill.objects.get_or_create(name__iexact=name, defaults={"name": name})[0]
                for name in self.cleaned_data["skill_names"]
            ]
            user.skills.set(skills)
        return user
