import json
from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models.functions import Lower
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from projects.models import Project
from team_finder.constants import SKILL_NAME_MAX_LENGTH, SKILL_SUGGESTION_LIMIT

from .models import Skill


@require_GET
def suggestions(request):
    matches = Skill.objects.filter(name__istartswith=request.GET.get("q", "").strip()).order_by(
        Lower("name"), "pk"
    )
    return JsonResponse(list(matches.values("id", "name")[:SKILL_SUGGESTION_LIMIT]), safe=False)


@login_required
@require_POST
@transaction.atomic
def update_skill(request, *, user_id=None, project_id=None, skill_id=None):
    if project_id is None:
        target = get_object_or_404(get_user_model().objects.select_for_update(), pk=user_id)
        owner_id = target.pk
    else:
        target = get_object_or_404(Project.objects.select_for_update(), pk=project_id)
        owner_id = target.owner_id
    if owner_id != request.user.pk:
        raise PermissionDenied
    if skill_id is not None:
        skill = get_object_or_404(target.skills, pk=skill_id)
        target.skills.remove(skill)
        return JsonResponse({"status": "ok"})

    try:
        data = (
            json.loads(request.body) if request.content_type == "application/json" else request.POST
        )
        if not isinstance(data, dict):
            raise ValueError
        if "skill_id" in data:
            skill = get_object_or_404(Skill, pk=int(data["skill_id"]))
            created = False
        else:
            name = data.get("name")
            if (
                not isinstance(name, str)
                or not 0 < len(name.strip()) <= SKILL_NAME_MAX_LENGTH
                or "," in name
            ):
                raise ValueError
            name = name.strip()
            skill, created = Skill.objects.get_or_create(name__iexact=name, defaults={"name": name})
    except (ValueError, TypeError, OverflowError):
        return JsonResponse(
            {"error": "Укажите название или идентификатор навыка"}, status=HTTPStatus.BAD_REQUEST
        )
    added = not target.skills.filter(pk=skill.pk).exists()
    target.skills.add(skill)
    return JsonResponse({"skill_id": skill.pk, "created": created, "added": added})
