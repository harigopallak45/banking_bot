from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    current_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self) -> str:
        return self.user.username  # Correctly accessing the 'username' field of the related User model

# Transaction Model
class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - ₹{self.amount} - {self.description}"

    class Meta:
        permissions = [
            ("can_view_transactions", "Can view transactions"),
            ("can_edit_transactions", "Can edit transactions"),
        ]

# Frequent Transfer Model
class FrequentTransfer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='frequent_transfers')
    recipient_name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.user.username} - {self.recipient_name} - ₹{self.amount}"

# Loan Model
class Loan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='loans')
    loan_type = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.user.username} - {self.loan_type} - ₹{self.amount}"

# Fixed Deposit Model
class FixedDeposit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fixed_deposits')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    duration = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.user.username} - ₹{self.amount} ({self.duration})"

# Signal to create UserProfile when a User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

# Signal to save UserProfile when a User is saved
@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # Make sure the user has a profile, and save it
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()
