from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    enrollment_number = models.CharField(max_length=100, blank=True, null=True, unique=True)
    contact = models.CharField(max_length=10, blank=True, null=True)


    def __str__(self):
        return self.username
