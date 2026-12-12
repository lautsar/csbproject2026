from django.db import models
from datetime import date

class CustomUser(models.Model):
	username = models.CharField(max_length=50)
	password = models.CharField(max_length=50)

class Task(models.Model):
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    deadline = models.DateField(blank=True, null=True)
    status = models.BooleanField(default=False)

