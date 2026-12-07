from django.contrib.auth import authenticate, get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import ensure_csrf_cookie

from team_finder.service import paginate

from .forms import LoginForm, ProfileForm, RegisterForm

User = get_user_model()


def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("projects:list")
    return render(request, "users/register.html", {"form": form})


def sign_in(request):
    form = LoginForm(request.POST or None)
    if form.is_valid():
        user = authenticate(
            request,
            email=form.cleaned_data["email"].lower(),
            password=form.cleaned_data["password"],
        )
        if user:
            login(request, user)
            target = request.GET.get("next")
            if target and url_has_allowed_host_and_scheme(
                target, {request.get_host()}, request.is_secure()
            ):
                return redirect(target)
            return redirect("projects:list")
        form.add_error(None, "Неверный имейл или пароль")
    return render(request, "users/login.html", {"form": form})


def sign_out(request):
    logout(request)
    return redirect("projects:list")


@login_required
@transaction.atomic
def edit_profile(request):
    user = request.user
    form = ProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=user,
        initial={"skill_names": ", ".join(user.skills.values_list("name", flat=True))},
    )
    if form.is_valid():
        form.save()
        return redirect("users:detail", user.pk)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        update_session_auth_hash(request, form.save())
        return redirect("users:detail", request.user.pk)
    return render(request, "users/change_password.html", {"form": form})


@ensure_csrf_cookie
def profile(request, user_id):
    user = get_object_or_404(
        User.objects.prefetch_related("skills", "owned_projects__participants"), pk=user_id
    )
    return render(request, "users/user-details.html", {"user": user})


def participants(request):
    users = User.objects.order_by("-pk")
    filters = {
        "owners-of-favorite-projects": "owned_projects__interested_users",
        "owners-of-participating-projects": "owned_projects__participants",
        "interested-in-my-projects": "favorites__owner",
        "participants-of-my-projects": "participated_projects__owner",
    }
    selected = request.GET.get("filter") if request.user.is_authenticated else None
    if selected in filters:
        users = users.filter(**{filters[selected]: request.user}).distinct()
    else:
        selected = None
    page = paginate(request, users)
    return render(
        request,
        "users/participants.html",
        {
            "participants": page.object_list,
            "page_obj": page,
            "active_filter": selected,
            "query_prefix": f"filter={selected}&" if selected else "",
        },
    )
