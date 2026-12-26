from datetime import time
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit
from habits.services import send_telegram_message
from habits.tasks import send_habit_reminders
from users.models import User


class HabitTrackerTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="owner@example.com",
            password="strongpassword123",
            tg_chat_id="123456789",
        )
        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="strongpassword123",
        )
        self.client.force_authenticate(user=self.user)

        self.pleasant_habit = Habit.objects.create(
            user=self.user,
            place="Дома",
            time=time(20, 0),
            action="Выпить травяной чай",
            is_pleasant=True,
            duration=60,
            periodicity=1,
            is_public=False,
        )
        self.useful_habit = Habit.objects.create(
            user=self.user,
            place="Парк",
            time=time(8, 0),
            action="Пробежка 10 минут",
            is_pleasant=False,
            reward="Вкусный завтрак",
            duration=120,
            periodicity=1,
            is_public=True,
        )

    def test_user_registration_and_login(self):
        self.client.force_authenticate(user=None)
        reg_url = reverse("users:register")
        response = self.client.post(
            reg_url,
            {"email": "newuser@example.com", "password": "password123"},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        login_url = reverse("users:login")
        login_res = self.client.post(
            login_url,
            {"email": "newuser@example.com", "password": "password123"},
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_res.data)

    def test_create_habit_success(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "Офис",
            "time": "12:00:00",
            "action": "Выпить стакан воды",
            "is_pleasant": False,
            "related_habit": self.pleasant_habit.id,
            "periodicity": 1,
            "duration": 30,
            "is_public": False,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 3)

    def test_validator_reward_and_related_habit_together(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "Офис",
            "time": "12:00:00",
            "action": "Растяжка",
            "related_habit": self.pleasant_habit.id,
            "reward": "Кофе",
            "duration": 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_duration_exceeds_120(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "Дом",
            "time": "09:00:00",
            "action": "Чтение книги",
            "reward": "Отдых",
            "duration": 150,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_related_habit_must_be_pleasant(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "Дом",
            "time": "09:00:00",
            "action": "Медитация",
            "related_habit": self.useful_habit.id,
            "duration": 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_pleasant_habit_cannot_have_reward(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "Дом",
            "time": "21:00:00",
            "action": "Теплая ванна",
            "is_pleasant": True,
            "reward": "Шоколад",
            "duration": 120,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validator_periodicity_more_than_7_days(self):
        url = reverse("habits:habit-list-create")
        data = {
            "place": "Дом",
            "time": "10:00:00",
            "action": "Уборка стола",
            "reward": "Сериал",
            "periodicity": 8,
            "duration": 100,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_permissions_other_user_cannot_modify(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("habits:habit-detail", kwargs={"pk": self.useful_habit.id})
        response = self.client.patch(url, {"place": "Взломано"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        del_response = self.client.delete(url)
        self.assertEqual(del_response.status_code, status.HTTP_403_FORBIDDEN)

    def test_public_habits_list(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("habits:habit-public-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_pagination_5_items_per_page(self):
        for i in range(6):
            Habit.objects.create(
                user=self.user,
                place="Дом",
                time=time(10, i),
                action=f"Привычка {i}",
                reward="Награда",
                duration=60,
            )
        url = reverse("habits:habit-list-create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 5)
        self.assertEqual(response.data["count"], 8)

    @patch("habits.services.requests.post")
    def test_send_telegram_message_and_celery_task(self, mock_post):
        mock_post.return_value.status_code = 200
        now = timezone.localtime(timezone.now())
        habit = Habit.objects.create(
            user=self.user,
            place="Кухня",
            time=now.time().replace(second=0, microsecond=0),
            action="Выпить витамины",
            reward="Кофе",
            duration=30,
            periodicity=1,
        )
        send_habit_reminders()
        habit.refresh_from_db()
        self.assertEqual(habit.last_sent, now.date())
        self.assertTrue(mock_post.called)
        self.assertTrue(send_telegram_message("123456789", "Тест"))
