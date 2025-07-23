from django.db import models

from tables.models import Table
from django.contrib.auth.models import User



class Reservation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    email = models.EmailField()
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    guests = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.user.username} - Table {self.table.number} on {self.date} at {self.time}"
