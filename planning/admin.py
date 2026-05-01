from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Planning)
admin.site.register(FreeTime)
admin.site.register(Task)
admin.site.register(TaskDependency)
