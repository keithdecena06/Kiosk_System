from django.db import models

class Card(models.Model):
    uid = models.CharField(max_length=50, unique=True)
    owner_name = models.CharField(max_length=100)

    def __str__(self):
        return self.uid