from django.urls import path, re_path

from users import skills

from . import views

app_name = "projects"
urlpatterns = [
    path("list/", views.project_list, name="list"),
    path("favorites/", views.favorites, name="favorites"),
    path("create-project/", views.edit, name="create"),
    path("<int:project_id>/", views.detail, name="detail"),
    path("<int:project_id>/edit/", views.edit, name="edit"),
    path("<int:project_id>/complete/", views.complete),
    re_path(r"^(?P<project_id>[0-9]+)/toggle-participate/?$", views.participate),
    path("<int:project_id>/toggle-favorite/", views.favorite),
    path("skills/", skills.suggestions),
    re_path(r"^(?P<project_id>[0-9]+)/skills/add/?$", skills.update_skill),
    path("<int:project_id>/skills/<int:skill_id>/remove/", skills.update_skill),
]
