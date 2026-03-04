from django.db import models

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField()
    location = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total_tickets = models.IntegerField()
    tickets_remaining = models.IntegerField()

    def __str__(self):
        return self.title