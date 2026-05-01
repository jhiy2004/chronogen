from django.contrib.auth.models import User
from django.db import models
import datetime

from django.db.models.functions import Now

class Planning(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, help_text="The owner of this planning")
    start = models.DateField(help_text="The start date of the planning")
    end = models.DateField(help_text="The end date of the planning")
    created_at = models.DateTimeField(db_default=Now(),help_text="The timestamp of planning creation")

    def __str__(self) -> str:
        return f'{self.user.username if self.user.email == '' else self.user.email} | {self.start} -> {self.end}'

    def is_valid_start_end(self) -> bool:
        return self.start < self.end

    def contains_interval(self, start: datetime.datetime, end: datetime.datetime) -> bool:
        return start.date() >= self.start and end.date() <= self.end

class FreeTime(models.Model):
    start = models.DateTimeField(help_text="The end datetime of this freetime chunk, should be at the same day as end")
    end = models.DateTimeField(help_text="The end datetime of this freetime chunk, should be at the same day as start")
    planning = models.ForeignKey(Planning, on_delete=models.CASCADE, help_text="The planning associate with this freetime")

    def __str__(self) -> str:
        return f'{self.start.date()} | {self.start.time()} - {self.end.time()}'

    def is_valid_start_end(self) -> bool:
        return self.start < self.end and self.start.date() == self.end.date()

    def overlap(self, rhs: FreeTime) -> bool:
        return self.start < rhs.end and rhs.start < self.end

    def contains_interval(self, start: datetime.datetime, end: datetime.datetime) -> bool:
        return start >= self.start and end <= self.end

class Task(models.Model):
    planning = models.ForeignKey(Planning, on_delete=models.CASCADE, help_text="The planning which this task is associate")
    name = models.CharField(max_length=100, help_text="The name of the task")
    duration = models.PositiveIntegerField(help_text="The duration in minutes of the task")
    min_alloc_duration = models.PositiveIntegerField(help_text="The min duration for a session of this task")
    max_day_duration = models.PositiveIntegerField(help_text="The max duration permited inside a same day of this task")
    depends_on = models.ManyToManyField(
        "self",
        through="TaskDependency",
        symmetrical=False,
        related_name="required_for",
        help_text="The tasks which this depends on"
    )

    def __str__(self) -> str:
        return f'{self.name} ({self.duration})'

    def is_valid_durations(self) -> bool:
        return self.min_alloc_duration <= self.max_day_duration

class TaskDependency(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="dependencies",
        help_text="The task which depends on 'depends_on' task"
    )

    depends_on = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="dependents",
        help_text="The task which is depended by 'task'"
    )

    class Meta:
        unique_together = ("task", "depends_on")

    def __str__(self) -> str:
        return f'{self.task.name} -> ({self.depends_on.name})'
