from django.db.models import Count, Exists, OuterRef, Value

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
