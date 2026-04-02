from django.contrib import admin

# Register your agent_models here.
from django.contrib import admin
from . import models

admin.site.register(models.Area)
admin.site.register(models.DepartmentGroup)
admin.site.register(models.User)
admin.site.register(models.DemandCategory)
admin.site.register(models.Module)
admin.site.register(models.Intern)
admin.site.register(models.Requirement)
admin.site.register(models.MonthDemand)
