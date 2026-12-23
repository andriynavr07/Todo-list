from datetime import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from todo.models import Tag, Task

TASK_LIST_URL = reverse("todo:task-list")
TAG_LIST_URL = reverse("todo:tag-list")


class TaskViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.tag = Tag.objects.create(name="home")
        cls.task = Task.objects.create(content="Clean windows")
        cls.task.tags.add(cls.tag)

    def test_home_page_url(self):
        self.assertEqual(TASK_LIST_URL, "/")

    def test_home_page_shows_task(self):
        response = self.client.get(TASK_LIST_URL)
        self.assertTemplateUsed(response, "todo/task_list.html")
        self.assertContains(response, "Clean windows")
        self.assertContains(response, "Not done")
        self.assertContains(response, "home")
        self.assertContains(response, "Complete")
        self.assertNotContains(response, "Deadline")

    def test_create_task(self):
        response = self.client.post(
            reverse("todo:task-create"),
            {
                "content": "Buy milk",
                "deadline": "2030-01-15T14:30",
                "tags": [self.tag.pk],
            },
        )
        self.assertRedirects(response, TASK_LIST_URL)
        task = Task.objects.get(content="Buy milk")
        self.assertEqual(
            timezone.localtime(task.deadline).strftime("%Y-%m-%d %H:%M"),
            "2030-01-15 14:30",
        )
        self.assertEqual(list(task.tags.all()), [self.tag])

    def test_create_task_without_deadline_and_tags(self):
        self.client.post(reverse("todo:task-create"), {"content": "Rest"})
        self.assertIsNone(Task.objects.get(content="Rest").deadline)

    def test_create_task_requires_content(self):
        response = self.client.post(
            reverse("todo:task-create"), {"content": ""}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("content", response.context["form"].errors)

    def test_update_task(self):
        response = self.client.post(
            reverse("todo:task-update", args=[self.task.pk]),
            {"content": "Clean the kitchen"},
        )
        self.assertRedirects(response, TASK_LIST_URL)
        self.task.refresh_from_db()
        self.assertEqual(self.task.content, "Clean the kitchen")

    def test_update_form_is_prefilled_with_deadline(self):
        self.task.deadline = timezone.make_aware(
            datetime(2030, 1, 15, 14, 30)
        )
        self.task.save()
        response = self.client.get(
            reverse("todo:task-update", args=[self.task.pk])
        )
        self.assertContains(response, 'value="2030-01-15T14:30"')

    def test_delete_task(self):
        response = self.client.post(
            reverse("todo:task-delete", args=[self.task.pk])
        )
        self.assertRedirects(response, TASK_LIST_URL)
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_toggle_status(self):
        url = reverse("todo:task-toggle-status", args=[self.task.pk])

        response = self.client.post(url, follow=True)
        self.assertRedirects(response, TASK_LIST_URL)
        self.assertContains(response, "Undo")
        self.task.refresh_from_db()
        self.assertTrue(self.task.is_done)

        self.client.post(url)
        self.task.refresh_from_db()
        self.assertFalse(self.task.is_done)

    def test_toggle_status_rejects_get(self):
        response = self.client.get(
            reverse("todo:task-toggle-status", args=[self.task.pk])
        )
        self.assertEqual(response.status_code, 405)


class TagViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.tag = Tag.objects.create(name="work")

    def test_tag_list(self):
        response = self.client.get("/tags/")
        self.assertTemplateUsed(response, "todo/tag_list.html")
        self.assertContains(response, "work")

    def test_create_tag(self):
        response = self.client.post(
            reverse("todo:tag-create"), {"name": "shop"}
        )
        self.assertRedirects(response, TAG_LIST_URL)
        self.assertTrue(Tag.objects.filter(name="shop").exists())

    def test_tag_name_must_be_unique(self):
        response = self.client.post(
            reverse("todo:tag-create"), {"name": "work"}
        )
        self.assertIn("name", response.context["form"].errors)
        self.assertEqual(Tag.objects.count(), 1)

    def test_update_tag(self):
        response = self.client.post(
            reverse("todo:tag-update", args=[self.tag.pk]), {"name": "job"}
        )
        self.assertRedirects(response, TAG_LIST_URL)
        self.tag.refresh_from_db()
        self.assertEqual(self.tag.name, "job")

    def test_delete_tag_keeps_task(self):
        task = Task.objects.create(content="Complete project")
        task.tags.add(self.tag)
        response = self.client.post(
            reverse("todo:tag-delete", args=[self.tag.pk])
        )
        self.assertRedirects(response, TAG_LIST_URL)
        self.assertFalse(Tag.objects.exists())
        self.assertTrue(Task.objects.filter(pk=task.pk).exists())
