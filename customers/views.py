from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import ListAPIView
from .models import Customer
from .serializers import CustomerSerializer
from loans.models import Loan
from loans.serializers import LoanSerializer
from django.shortcuts import get_object_or_404

class CustomerListView(ListAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

class RegisterCustomerView(APIView):
    def post(self, request):
        data = request.data
        monthly_income = int(data.get('monthly_income'))
        approved_limit = round((36 * monthly_income) / 100000) * 100000

        customer = Customer.objects.create(
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            age=data.get('age'),
            phone_number=data.get('phone_number'),
            monthly_salary=monthly_income,
            approved_limit=approved_limit
        )

        response_data = {
            "customer_id": customer.customer_id,
            "name": f"{customer.first_name} {customer.last_name}",
            "age": customer.age,
            "monthly_income": customer.monthly_salary,
            "approved_limit": customer.approved_limit,
            "phone_number": customer.phone_number
        }

        return Response(response_data, status=status.HTTP_201_CREATED)

class ViewCustomerLoansView(APIView):
    def get(self, request, customer_id):
        customer = get_object_or_404(Customer, customer_id=customer_id)
        loans = Loan.objects.filter(customer=customer)
        loan_list = []

        for loan in loans:
            repayments_left = loan.tenure - loan.emis_paid_on_time
            loan_list.append({
                "loan_id": loan.loan_id,
                "loan_amount": loan.loan_amount,
                "interest_rate": loan.interest_rate,
                "monthly_installment": loan.monthly_payment,
                "repayments_left": repayments_left
            })

        return Response(loan_list, status=status.HTTP_200_OK)
