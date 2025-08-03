from django.core.management.base import BaseCommand
import pandas as pd
from customers.models import Customer

class Command(BaseCommand):
    help = 'Import customer data from Excel'

    def handle(self, *args, **kwargs):
        df = pd.read_excel('customer_data.xlsx')

        for index, row in df.iterrows():
            full_name = f"{row['First Name']} {row['Last Name']}"
            customer, created = Customer.objects.get_or_create(
                customer_id=row['CustomerID'],
                defaults={
                    'name': full_name,
                    'age': row['Age'],
                    'gender': 'N/A',  # Since gender column is missing
                    'income': row['Monthly Salary']
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Added {customer.name}"))
            else:
                self.stdout.write(f"{customer.name} already exists")
