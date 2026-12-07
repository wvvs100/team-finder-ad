from django.urls import path, re_path

from . import skills, views
from .models import User

app_name = "users"
urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.sign_in, name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("edit-profile/", views.edit_profile, name="edit"),
    path("change-password/", views.change_password, name="password"),
    path("list/", views.participants, name="list"),
    path("<int:pk>/", views.profile, name="detail"),
    path("skills/", skills.suggestions),
    re_path(r"^(?P<pk>[0-9]+)/skills/add/?$", skills.update_skill, {"model": User}),
    path("<int:pk>/skills/<int:skill_id>/remove/", skills.update_skill, {"model": User}),
]
