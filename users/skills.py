import json

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models.functions import Lower
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from projects.models import Project

from .models import Skill


@require_GET
def suggestions(request):
    matches = Skill.objects.filter(name__istartswith=request.GET.get("q", "").strip()).order_by(
        Lower("name"), "pk"
    )
    return JsonResponse(list(matches.values("id", "name")[:10]), safe=False)


@login_required
@require_POST
@transaction.atomic
def update_skill(request, pk, model, skill_id=None):
    target = get_object_or_404(model.objects.select_for_update(), pk=pk)
    owner_id = target.owner_id if model is Project else target.pk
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
            if not isinstance(name, str) or not 0 < len(name.strip()) <= 80 or "," in name:
                raise ValueError
            name = name.strip()
            skill, created = Skill.objects.get_or_create(name__iexact=name, defaults={"name": name})
    except (ValueError, TypeError, OverflowError):
        return JsonResponse({"error": "Укажите название или идентификатор навыка"}, status=400)
    added = not target.skills.filter(pk=skill.pk).exists()
    target.skills.add(skill)
    return JsonResponse({"skill_id": skill.pk, "created": created, "added": added})
