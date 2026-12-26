from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from habits.services import send_telegram_message


@shared_task
def send_habit_reminders():
    """Проверяет привычки на текущее время и отправляет напоминания в Telegram."""
    now = timezone.localtime(timezone.now())
    current_date = now.date()
    current_hour = now.hour
    current_minute = now.minute

    habits = (
        Habit.objects.select_related("user", "related_habit")
        .filter(
            time__hour=current_hour,
            time__minute=current_minute,
            user__tg_chat_id__isnull=False,
        )
        .exclude(user__tg_chat_id="")
    )

    for habit in habits:
        if habit.last_sent:
            next_send_date = habit.last_sent + timedelta(days=habit.periodicity)
            if current_date < next_send_date:
                continue

        message = (
            f"Напоминание о привычке!\n"
            f"Я буду {habit.action} в {habit.time.strftime('%H:%M')} в {habit.place}."
        )
        if habit.reward:
            message += f"\nВознаграждение: {habit.reward}"
        elif habit.related_habit:
            message += f"\nСвязанная приятная привычка: {habit.related_habit.action}"

        if send_telegram_message(habit.user.tg_chat_id, message):
            habit.last_sent = current_date
            habit.save(update_fields=["last_sent"])
