from django.db import models

class Device(models.Model):
    device_code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    status = models.CharField(max_length=20, default="offline")
    create_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
