from django.urls import path, re_path

from users import skills

from . import views
from .models import Project

app_name = "projects"
urlpatterns = [
    path("list/", views.project_list, name="list"),
    path("favorites/", views.favorites, name="favorites"),
    path("create-project/", views.edit, name="create"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/edit/", views.edit, name="edit"),
    path("<int:pk>/complete/", views.complete),
    re_path(r"^(?P<pk>[0-9]+)/toggle-participate/?$", views.participate),
    path("<int:pk>/toggle-favorite/", views.favorite),
    path("skills/", skills.suggestions),
    re_path(r"^(?P<pk>[0-9]+)/skills/add/?$", skills.update_skill, {"model": Project}),
    path("<int:pk>/skills/<int:skill_id>/remove/", skills.update_skill, {"model": Project}),
]
