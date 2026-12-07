from django import forms

from users.forms import GithubForm

from .models import Project


class ProjectForm(GithubForm):
    status = forms.ChoiceField(label="Статус", choices=[("open", "Открыт"), ("closed", "Закрыт")])

    class Meta:
        model = Project
        fields = ("name", "description", "github_url", "status")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Опишите ваш проект…"}),
            "github_url": forms.URLInput(
                attrs={"placeholder": "https://github.com/username/repository"}
            ),
        }
