from django.db import models
from django.contrib.auth.models import User


class Ticket(models.Model):
    PURCHASE_TYPE_CHOICES = [
        ('manual', '수동'),
        ('auto', '자동'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    numbers = models.CharField(max_length=50)
    purchase_type = models.CharField(max_length=10, choices=PURCHASE_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def number_list(self):
        return list(map(int, self.numbers.split(',')))

    def __str__(self):
        return f"{self.user.username} - {self.numbers}"


class Draw(models.Model):
    round_number = models.PositiveIntegerField(unique=True)
    winning_numbers = models.CharField(max_length=50)
    bonus_number = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def winning_number_list(self):
        return list(map(int, self.winning_numbers.split(',')))

    def __str__(self):
        return f"{self.round_number}회차 - {self.winning_numbers} + {self.bonus_number}"


class WinningResult(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE)
    draw = models.ForeignKey(Draw, on_delete=models.CASCADE)
    match_count = models.PositiveIntegerField()
    bonus_match = models.BooleanField(default=False)
    rank = models.CharField(max_length=20)
    checked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ticket.user.username} - {self.rank}"