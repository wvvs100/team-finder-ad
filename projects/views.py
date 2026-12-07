from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from team_finder.constants import PROJECT_CLOSED
from team_finder.service import paginate

from .forms import ProjectForm
from .models import Project
from .service import cards


@ensure_csrf_cookie
def project_list(request):
    page = paginate(request, cards(request.user))
    return render(
        request, "projects/project_list.html", {"projects": page.object_list, "page_obj": page}
    )


@login_required
@ensure_csrf_cookie
def favorites(request):
    projects = cards(request.user).filter(interested_users=request.user)
    return render(request, "projects/favorite_projects.html", {"projects": projects})


@ensure_csrf_cookie
def detail(request, project_id):
    project = get_object_or_404(
        cards(request.user).prefetch_related("participants", "skills"), pk=project_id
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
@transaction.atomic
def edit(request, project_id=None):
    project = (
        get_object_or_404(Project.objects.select_for_update(), pk=project_id)
        if project_id is not None
        else Project(owner=request.user)
    )
    if project.owner_id != request.user.pk:
        raise PermissionDenied
    form = ProjectForm(request.POST or None, instance=project)
    if form.is_valid():
        form.save()
        project.participants.add(request.user)
        return redirect("projects:detail", project.pk)
    return render(
        request, "projects/create-project.html", {"form": form, "is_edit": project_id is not None}
    )


@login_required
@require_POST
@transaction.atomic
def complete(request, project_id):
    project = get_object_or_404(Project.objects.select_for_update(), pk=project_id)
    if project.owner_id != request.user.pk:
        raise PermissionDenied
    if not project.is_open:
        return JsonResponse({"error": "Проект уже закрыт"}, status=HTTPStatus.CONFLICT)
    project.status = PROJECT_CLOSED
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": project.status})


@login_required
@require_POST
@transaction.atomic
def participate(request, project_id):
    project = get_object_or_404(Project.objects.select_for_update(), pk=project_id)
    if project.owner_id == request.user.pk:
        raise PermissionDenied
    joined = project.participants.filter(pk=request.user.pk).exists()
    if joined:
        project.participants.remove(request.user)
    elif project.is_open:
        project.participants.add(request.user)
    else:
        return JsonResponse({"error": "Набор закрыт"}, status=HTTPStatus.CONFLICT)
    return JsonResponse({"status": "ok", "participant": not joined})


@login_required
@require_POST
@transaction.atomic
def favorite(request, project_id):
    project = get_object_or_404(Project.objects.select_for_update(), pk=project_id)
    saved = request.user.favorites.filter(pk=project_id).exists()
    if saved:
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return JsonResponse({"status": "ok", "favorited": not saved})
