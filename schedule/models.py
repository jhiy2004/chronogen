from django.db import models
from django.db.models.functions import Now

from planning.models import Planning, Task, FreeTime

# Create your models here.
class Schedule(models.Model):
    planning = models.ForeignKey(Planning, on_delete=models.CASCADE, help_text="The planning which this schedule came from")
    created_at = models.DateTimeField(db_default=Now(), help_text="The timestamp of the creation of this schedule")

    def __str__(self) -> str:
        return f'{self.planning.start} - {self.planning.end} | {self.created_at}'

class ScheduleTask(models.Model):
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, help_text="The schedule which this task came from")
    task = models.ForeignKey(Task, on_delete=models.CASCADE, help_text="The task which this came from")
    start = models.DateTimeField(help_text="The start datetime of this task, should be at the same day as end")
    end = models.DateTimeField(help_text="The end datetime of this task, should be at the same day as start")

    def fits_in(self, freetime: FreeTime) -> bool:
        return freetime.contains_interval(self.start, self.end)

    def is_valid_start_end(self) -> bool:
        return self.start < self.end and self.start.date() == self.end.date()

    def __str__(self) -> str:
        return f'{self.task.name}: {self.start.time()} - {self.end.time()}'
