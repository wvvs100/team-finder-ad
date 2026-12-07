from django.urls import path, re_path

from . import skills, views

app_name = "users"
urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.sign_in, name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("edit-profile/", views.edit_profile, name="edit"),
    path("change-password/", views.change_password, name="password"),
    path("list/", views.participants, name="list"),
    path("<int:user_id>/", views.profile, name="detail"),
    path("skills/", skills.suggestions),
    re_path(r"^(?P<user_id>[0-9]+)/skills/add/?$", skills.update_skill),
    path("<int:user_id>/skills/<int:skill_id>/remove/", skills.update_skill),
]
