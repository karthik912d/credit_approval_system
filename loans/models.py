from django.db import models
from customers.models import Customer

class Loan(models.Model):
    loan_id = models.CharField(max_length=100, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    amount = models.FloatField()
    status = models.CharField(max_length=50)
    date = models.DateField()

    def __str__(self):
        return f"{self.loan_id} - {self.customer.name}"
