from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Exists, OuterRef, Value
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .forms import ProjectForm
from .models import Project


def cards(user):
    favorite = (
        Exists(user.favorites.filter(pk=OuterRef("pk"))) if user.is_authenticated else Value(False)
    )
    return (
        Project.objects.select_related("owner")
        .annotate(is_favorite=favorite, member_count=Count("participants"))
        .order_by("-created_at", "-pk")
    )


@ensure_csrf_cookie
def project_list(request):
    page = Paginator(cards(request.user), 12).get_page(request.GET.get("page"))
    return render(
        request, "projects/project_list.html", {"projects": page.object_list, "page_obj": page}
    )


@login_required
@ensure_csrf_cookie
def favorites(request):
    projects = cards(request.user).filter(interested_users=request.user)
    return render(request, "projects/favorite_projects.html", {"projects": projects})


@ensure_csrf_cookie
def detail(request, pk):
    project = get_object_or_404(
        cards(request.user).prefetch_related("participants", "skills"), pk=pk
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
@transaction.atomic
def edit(request, pk=None):
    project = (
        get_object_or_404(Project.objects.select_for_update(), pk=pk)
        if pk
        else Project(owner=request.user)
    )
    if project.owner_id != request.user.pk:
        raise PermissionDenied
    form = ProjectForm(request.POST if request.method == "POST" else None, instance=project)
    if request.method == "POST" and form.is_valid():
        form.save()
        project.participants.add(request.user)
        return redirect("projects:detail", project.pk)
    return render(request, "projects/create-project.html", {"form": form, "is_edit": bool(pk)})


@login_required
@require_POST
@transaction.atomic
def complete(request, pk):
    project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
    if project.owner_id != request.user.pk:
        raise PermissionDenied
    if project.status != "open":
        return JsonResponse({"error": "Проект уже закрыт"}, status=409)
    project.status = "closed"
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": "closed"})


@login_required
@require_POST
@transaction.atomic
def participate(request, pk):
    project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
    if project.owner_id == request.user.pk:
        raise PermissionDenied
    joined = project.participants.filter(pk=request.user.pk).exists()
    if joined:
        project.participants.remove(request.user)
    elif project.status == "open":
        project.participants.add(request.user)
    else:
        return JsonResponse({"error": "Набор закрыт"}, status=409)
    return JsonResponse({"status": "ok", "participant": not joined})


@login_required
@require_POST
@transaction.atomic
def favorite(request, pk):
    project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
    saved = request.user.favorites.filter(pk=pk).exists()
    if saved:
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return JsonResponse({"status": "ok", "favorited": not saved})
