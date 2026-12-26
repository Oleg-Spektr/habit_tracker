from rest_framework.serializers import ValidationError


class RewardOrRelatedHabitValidator:
    """Исключает одновременный выбор связанной привычки и вознаграждения."""

    def __init__(self, reward_field, related_field):
        self.reward_field = reward_field
        self.related_field = related_field

    def __call__(self, attrs):
        reward = attrs.get(self.reward_field)
        related = attrs.get(self.related_field)
        if reward and related:
            raise ValidationError(
                "Нельзя одновременно заполнять и вознаграждение, и связанную привычку."
            )


class DurationValidator:
    """Время выполнения должно быть не больше 120 секунд."""

    def __init__(self, field):
        self.field = field

    def __call__(self, attrs):
        duration = attrs.get(self.field)
        if duration is not None and duration > 120:
            raise ValidationError(
                "Время выполнения не может превышать 120 секунд."
            )


class RelatedHabitIsPleasantValidator:
    """В связанные привычки могут попадать только приятные привычки."""

    def __init__(self, field):
        self.field = field

    def __call__(self, attrs):
        related = attrs.get(self.field)
        if related and not related.is_pleasant:
            raise ValidationError(
                "В связанные привычки можно добавлять только привычки с признаком приятной."
            )


class PleasantHabitValidator:
    """У приятной привычки не может быть вознаграждения или связанной привычки."""

    def __init__(self, is_pleasant_field, reward_field, related_field):
        self.is_pleasant_field = is_pleasant_field
        self.reward_field = reward_field
        self.related_field = related_field

    def __call__(self, attrs):
        is_pleasant = attrs.get(self.is_pleasant_field)
        reward = attrs.get(self.reward_field)
        related = attrs.get(self.related_field)
        if is_pleasant and (reward or related):
            raise ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки."
            )


class PeriodicityValidator:
    """Нельзя выполнять привычку реже, чем 1 раз в 7 дней."""

    def __init__(self, field):
        self.field = field

    def __call__(self, attrs):
        periodicity = attrs.get(self.field)
        if periodicity is not None and (periodicity < 1 or periodicity > 7):
            raise ValidationError(
                "Периодичность выполнения должна быть от 1 до 7 дней."
            )
