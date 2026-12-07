from tempfile import TemporaryDirectory

from django.test import Client, TestCase, override_settings

from projects.models import Project
from users.models import Skill, User


class TeamFinderTests(TestCase):
    @classmethod
    def setUpClass(cls):
        media = TemporaryDirectory()
        cls.addClassCleanup(media.cleanup)
        settings = override_settings(MEDIA_ROOT=media.name)
        settings.enable()
        cls.addClassCleanup(settings.disable)
        super().setUpClass()

    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            "owner@example.org", "Old-pass22", name="Анна", surname="Орлова"
        )
        cls.member = User.objects.create_user(
            "member@example.org", "Old-pass22", name="Иван", surname="Зотов"
        )
        cls.project = Project.objects.create(owner=cls.owner, name="Карта")
        cls.project.participants.add(cls.owner)

    def test_registration_login_and_password(self):
        response = self.client.post(
            "/users/register/",
            {
                "email": "A@example.org",
                "password": "Strong-pass92",
                "name": "Алиса",
                "surname": "Котова",
            },
        )
        self.assertRedirects(response, "/projects/list/")
        user = User.objects.get(email="a@example.org")
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        self.client.logout()
        self.assertTrue(user.avatar.storage.exists(user.avatar.name))
        self.assertContains(
            self.client.post("/users/login/", {"email": user.email, "password": "wrong"}),
            "Неверный имейл или пароль",
        )
        self.assertRedirects(
            self.client.post(
                "/users/login/", {"email": "A@example.org", "password": "Strong-pass92"}
            ),
            "/projects/list/",
        )
        self.assertRedirects(
            self.client.post(
                "/users/change-password/",
                {
                    "old_password": "Strong-pass92",
                    "new_password1": "New-pass922",
                    "new_password2": "New-pass922",
                },
            ),
            f"/users/{user.pk}/",
        )
        self.client.get("/users/logout/")
        self.assertTrue(self.client.login(email=user.email, password="New-pass922"))

    def test_profile_validation(self):
        self.client.force_login(self.owner)
        form = {
            "name": "Анна",
            "surname": "Орлова",
            "email": self.owner.email,
            "phone": "89991234567",
            "github_url": "https://github.com/anna",
            "skill_names": "Python, SQL",
        }
        self.assertRedirects(
            self.client.post("/users/edit-profile/", form), f"/users/{self.owner.pk}/"
        )
        self.owner.refresh_from_db()
        self.assertEqual(self.owner.phone, "+79991234567")
        self.assertEqual(self.owner.skills.count(), 2)
        self.client.force_login(self.member)
        response = self.client.post(
            "/users/edit-profile/",
            {
                **form,
                "email": self.member.email,
                "phone": "+79991234567",
                "github_url": "https://example.com/",
            },
        )
        self.assertIn("phone", response.context["form"].errors)
        self.assertIn("github_url", response.context["form"].errors)
        self.assertFalse(self.member.skills.exists())

    def test_pages_and_pagination(self):
        self.assertRedirects(self.client.get("/"), "/project/list/")
        for url in [
            "/projects/list/",
            "/users/list/",
            f"/users/{self.owner.pk}/",
            f"/projects/{self.project.pk}/",
        ]:
            self.assertEqual(self.client.get(url).status_code, 200)
        Project.objects.bulk_create(
            [Project(owner=self.owner, name=f"Карта {i}") for i in range(12)]
        )
        self.assertEqual(len(self.client.get("/projects/list/").context["page_obj"]), 12)
        self.assertEqual(
            self.client.get("/projects/list/?page=2").context["page_obj"][0], self.project
        )
        self.assertEqual(self.client.get("/projects/favorites/").status_code, 302)

    def test_lifecycle_and_permissions(self):
        self.client.force_login(self.member)
        response = self.client.post(
            "/projects/create-project/", {"name": "Календарь", "status": "open"}
        )
        project = Project.objects.get(name="Календарь")
        self.assertRedirects(response, f"/projects/{project.pk}/")
        self.assertEqual(project.owner, self.member)
        self.assertTrue(project.participants.contains(self.member))
        base = f"/projects/{self.project.pk}/"
        self.assertEqual(self.client.post(base + "edit/").status_code, 403)
        self.assertEqual(self.client.post(base + "complete/").status_code, 403)
        self.assertTrue(self.client.post(base + "toggle-participate").json()["participant"])
        self.assertTrue(self.client.post(base + "toggle-favorite/").json()["favorited"])
        self.assertContains(self.client.get("/projects/favorites/"), self.project.name)
        for key in ["owners-of-favorite-projects", "owners-of-participating-projects"]:
            self.assertIn(
                self.owner, self.client.get("/users/list/", {"filter": key}).context["participants"]
            )
        self.client.force_login(self.owner)
        for key in ["interested-in-my-projects", "participants-of-my-projects"]:
            self.assertIn(
                self.member,
                self.client.get("/users/list/", {"filter": key}).context["participants"],
            )
        self.assertFalse(self.client.get("/projects/favorites/").context["projects"].exists())
        self.assertEqual(self.client.post(base + "complete/").json()["project_status"], "closed")
        self.assertEqual(self.client.post(base + "complete/").status_code, 409)
        self.client.force_login(self.member)
        self.assertFalse(self.client.post(base + "toggle-participate/").json()["participant"])
        self.assertEqual(self.client.post(base + "toggle-participate/").status_code, 409)
        self.assertFalse(self.client.post(base + "toggle-favorite/").json()["favorited"])

    def test_skill_endpoints(self):
        Skill.objects.bulk_create([Skill(name=f"Tech{i:02}") for i in range(15)])
        self.client.force_login(self.owner)
        for base in [f"/users/{self.owner.pk}", f"/projects/{self.project.pk}"]:
            response = self.client.post(
                base + "/skills/add", {"name": "Python"}, content_type="application/json"
            )
            data = response.json()
            self.assertTrue(data["added"])
            key = data["skill_id"]
            self.assertFalse(
                self.client.post(base + "/skills/add/", {"skill_id": key}).json()["added"]
            )
            self.assertEqual(self.client.post(f"{base}/skills/{key}/remove/").status_code, 200)
            self.assertTrue(Skill.objects.filter(pk=key).exists())
            self.assertEqual(self.client.post(f"{base}/skills/{key}/remove/").status_code, 404)
        suggestions = self.client.get("/users/skills/?q=tech").json()
        self.assertEqual([s["name"] for s in suggestions], [f"Tech{i:02}" for i in range(10)])
        self.client.force_login(self.member)
        self.assertEqual(
            self.client.post(f"/users/{self.owner.pk}/skills/add", {"name": "SQL"}).status_code, 403
        )
        self.assertEqual(
            self.client.post(
                f"/projects/{self.project.pk}/skills/add", {"name": "SQL"}
            ).status_code,
            403,
        )

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.member)
        url = f"/projects/{self.project.pk}/toggle-favorite/"
        self.assertEqual(client.post(url).status_code, 403)
        client.get("/projects/list/")
        self.assertEqual(
            client.post(url, HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value).status_code, 200
        )

    def test_admin_controls(self):
        admin = User.objects.create_superuser(
            "admin@example.org", "Local-admin22", name="А", surname="Б"
        )
        self.client.force_login(admin)
        for url in [
            "/admin/users/user/add/",
            f"/admin/users/user/{self.member.pk}/change/",
            f"/admin/users/user/{self.member.pk}/password/",
            f"/admin/projects/project/{self.project.pk}/change/",
        ]:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.member.is_active = False
        self.member.save(update_fields=["is_active"])
        self.assertFalse(self.client.login(email=self.member.email, password="Old-pass22"))

    def test_members_pagination_and_guest_filter(self):
        User.objects.bulk_create(
            [
                User(
                    email=f"reader{i}@example.org",
                    name="Анна",
                    surname="Котова",
                    avatar="sample.png",
                )
                for i in range(11)
            ]
        )
        page = self.client.get("/users/list/?filter=owners-of-favorite-projects").context[
            "page_obj"
        ]
        self.assertEqual(len(page), 12)
        self.assertEqual(page[0], User.objects.latest("pk"))
        self.assertEqual(self.client.get("/users/list/?page=2").context["page_obj"][0], self.owner)

    def test_skill_name_limit(self):
        self.client.force_login(self.owner)
        url = f"/users/{self.owner.pk}/skills/add/"
        name = "А" * 124
        self.assertEqual(self.client.post(url, {"name": name}).status_code, 200)
        self.assertEqual(self.client.post(url, {"name": name + "а"}).status_code, 400)
        profile = {
            "name": self.owner.name,
            "surname": self.owner.surname,
            "email": self.owner.email,
            "phone": "89991234567",
            "skill_names": name,
        }
        self.assertRedirects(
            self.client.post("/users/edit-profile/", profile), f"/users/{self.owner.pk}/"
        )
        profile["skill_names"] += "а"
        form = self.client.post("/users/edit-profile/", profile).context["form"]
        self.assertIn("124", form.errors["skill_names"][0])
