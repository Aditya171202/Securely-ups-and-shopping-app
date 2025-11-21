from django.db import models
from django.contrib.auth.models import User

class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    product_name = models.CharField(max_length=200)
    amount_cents = models.PositiveIntegerField()  # e.g. 499 for ₹4.99 (we'll use INR)
    currency = models.CharField(max_length=10, default='inr')
    stripe_session_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_payment_intent = models.CharField(max_length=255, blank=True, null=True)
    paid = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def amount_display(self):
        # show rupees
        return f"₹{self.amount_cents/100:.2f}"

    def __str__(self):
        return f"{self.user.username} - {self.product_name} - {self.amount_display()}"
