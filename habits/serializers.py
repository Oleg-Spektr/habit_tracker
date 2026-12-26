from rest_framework import serializers

from habits.models import Habit
from habits.validators import (
    DurationValidator,
    PeriodicityValidator,
    PleasantHabitValidator,
    RelatedHabitIsPleasantValidator,
    RewardOrRelatedHabitValidator,
)


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = (
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "duration",
            "is_public",
        )
        read_only_fields = ("user",)
        validators = [
            RewardOrRelatedHabitValidator("reward", "related_habit"),
            DurationValidator("duration"),
            RelatedHabitIsPleasantValidator("related_habit"),
            PleasantHabitValidator("is_pleasant", "reward", "related_habit"),
            PeriodicityValidator("periodicity"),
        ]

    def validate(self, attrs):
        if self.instance:
            full_attrs = {
                "reward": attrs.get("reward", self.instance.reward),
                "related_habit": attrs.get(
                    "related_habit", self.instance.related_habit
                ),
                "is_pleasant": attrs.get(
                    "is_pleasant", self.instance.is_pleasant
                ),
                "duration": attrs.get("duration", self.instance.duration),
                "periodicity": attrs.get(
                    "periodicity", self.instance.periodicity
                ),
            }
            for validator in self.Meta.validators:
                validator(full_attrs)
        return attrs
