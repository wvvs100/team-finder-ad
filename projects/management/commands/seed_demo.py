from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from projects.models import Project
from users.models import Skill, User


class Command(BaseCommand):
    help = "Создать учебные профили и проекты для локальной проверки."

    @transaction.atomic
    def handle(self, *args, **options):
        examples = [
            (
                "alex@example.com",
                "Алексей",
                "Иванов",
                "Пишу интерфейсы на React и TypeScript.",
                "React",
                "Социальная сеть для программистов",
                "Создаём платформу для общения разработчиков и поиска команды для проектов.",
            ),
            (
                "maria@yandex.ru",
                "Мария",
                "Петрова",
                "Проектирую интерфейсы мобильных приложений.",
                "Figma",
                "Мобильное приложение для фитнеса",
                "Ищем разработчика для дневника тренировок и питания.",
            ),
            (
                "dmitry@example.com",
                "Дмитрий",
                "Сидоров",
                "Разрабатываю сервисы на Python.",
                "Python",
                "Карта веломаршрутов",
                "Собираем проверенные маршруты с подсказками от местных велосипедистов.",
            ),
        ]
        accounts, projects = [], []
        for email, name, surname, about, skill_name, title, description in examples:
            user = User.objects.filter(email=email).first()
            if user is None:
                user = User.objects.create_user(
                    email, "password", name=name, surname=surname, about=about
                )
            elif not user.check_password("password") or user.is_staff:
                raise CommandError(f"Адрес {email} уже занят другим аккаунтом.")
            skill, _ = Skill.objects.get_or_create(name=skill_name)
            project, _ = Project.objects.get_or_create(
                owner=user, name=title, defaults={"description": description}
            )
            user.skills.add(skill)
            project.skills.add(skill)
            project.participants.add(user)
            accounts.append(user)
            projects.append(project)
        accounts[1].favorites.add(projects[0])
        projects[0].participants.add(accounts[1])
        ideas = [
            ("Книжный обмен", "Помогаем соседям обмениваться прочитанными книгами."),
            ("Дневник походов", "Собираем маршруты и фотографии в личный журнал путешествий."),
            (
                "Тренажёр собеседований",
                "Готовим короткие задания для практики технических интервью.",
            ),
            (
                "Афиша мастерских",
                "Объединяем городские занятия по керамике, рисунку и столярному делу.",
            ),
            ("Планировщик репетиций", "Помогаем музыкальным группам согласовать расписание."),
            (
                "Архив семейных историй",
                "Сохраняем воспоминания и оцифрованные фотографии в семейном альбоме.",
            ),
            (
                "Лаборатория звука",
                "Создаём браузерный инструмент для экспериментов с синтезом звука.",
            ),
            ("Разговорный клуб", "Подбираем собеседников для практики иностранных языков."),
            (
                "Карта доступной среды",
                "Отмечаем места с удобным входом для маломобильных посетителей.",
            ),
            (
                "Календарь забегов",
                "Собираем любительские старты и помогаем найти партнёра для тренировок.",
            ),
        ]
        for index, (title, description) in enumerate(ideas):
            owner = accounts[index % len(accounts)]
            project, _ = Project.objects.get_or_create(
                owner=owner, name=title, defaults={"description": description}
            )
            project.participants.add(owner)
        self.stdout.write(self.style.SUCCESS("Демо готово: три автора и 13 проектов."))
