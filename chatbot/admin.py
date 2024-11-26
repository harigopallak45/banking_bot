from django.contrib import admin
from .models import UserProfile, Transaction, FrequentTransfer, Loan, FixedDeposit

admin.site.register(UserProfile)
admin.site.register(Transaction)
admin.site.register(FrequentTransfer)
admin.site.register(Loan)
admin.site.register(FixedDeposit)

