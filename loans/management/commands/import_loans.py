from django.core.management.base import BaseCommand
import pandas as pd
from loans.models import Loan
from customers.models import Customer

class Command(BaseCommand):
    help = 'Import loan data from Excel'

    def handle(self, *args, **kwargs):
        df = pd.read_excel('loan_data.xlsx')

        for index, row in df.iterrows():
            try:
                customer = Customer.objects.get(customer_id=row['Customer ID'])
                
                # Determine loan status based on EMIs paid on Time
                status = 'PAID' if row['EMIs paid on Time'] == 'Yes' else 'UNPAID'

                loan, created = Loan.objects.get_or_create(
                    loan_id=row['Loan ID'],
                    defaults={
                        'customer': customer,
                        'amount': row['Loan Amount'],
                        'status': status,
                        'date': row['Date of Approval']
                    }
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Added Loan {loan.loan_id}"))
                else:
                    self.stdout.write(f"Loan {loan.loan_id} already exists")
            except Customer.DoesNotExist:
                self.stdout.write(self.style.ERROR(f"Customer {row['Customer ID']} does not exist"))
