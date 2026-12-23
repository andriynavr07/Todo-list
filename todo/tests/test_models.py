from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from todo.models import Tag, Task


class ModelTests(TestCase):
    def test_str(self):
        self.assertEqual(str(Tag(name="home")), "home")
        self.assertEqual(str(Task(content="Clean windows")), "Clean windows")

    def test_new_task_defaults(self):
        task = Task.objects.create(content="Buy milk")
        self.assertFalse(task.is_done)
        self.assertIsNone(task.deadline)
        self.assertIsNotNone(task.created_at)

    def test_tasks_ordered_not_done_first_then_newest(self):
        now = timezone.now()
        for content, is_done, age in (
            ("done old", True, 3),
            ("not done old", False, 4),
            ("done new", True, 1),
            ("not done new", False, 2),
        ):
            task = Task.objects.create(content=content, is_done=is_done)
            Task.objects.filter(pk=task.pk).update(
                created_at=now - timedelta(days=age)
            )
        self.assertEqual(
            [task.content for task in Task.objects.all()],
            ["not done new", "not done old", "done new", "done old"],
        )
