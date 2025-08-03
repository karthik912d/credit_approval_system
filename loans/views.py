from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import ListAPIView
from .models import Loan
from .serializers import LoanSerializer
from customers.models import Customer
from django.shortcuts import get_object_or_404
from django.db.models import Sum

class LoanListView(ListAPIView):
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer

class CheckEligibilityView(APIView):
    def post(self, request):
        customer_id = request.data.get('customer_id')
        loan_amount = float(request.data.get('loan_amount'))
        interest_rate = float(request.data.get('interest_rate'))
        tenure = int(request.data.get('tenure'))

        customer = get_object_or_404(Customer, customer_id=customer_id)
        current_loans = Loan.objects.filter(customer=customer, loan_approved=True)
        current_loan_sum = current_loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0

        if current_loan_sum + loan_amount > customer.approved_limit:
            credit_score = 0
        else:
            credit_score = 100
            total_loans = current_loans.count()
            if total_loans > 0:
                on_time_payments = current_loans.filter(emis_paid_on_time=True).count()
                credit_score -= (total_loans - on_time_payments) * 10

        approval = False
        corrected_interest_rate = interest_rate
        if credit_score > 50:
            approval = True
        elif 30 < credit_score <= 50 and interest_rate >= 12:
            approval = True
        elif 10 < credit_score <= 30 and interest_rate >= 16:
            approval = True
        elif credit_score <= 10:
            approval = False

        emi_sum = current_loans.aggregate(Sum('monthly_payment'))['monthly_payment__sum'] or 0
        if emi_sum > 0.5 * customer.monthly_salary:
            approval = False

        if credit_score <= 50 and interest_rate < 12:
            corrected_interest_rate = 12.0
        if credit_score <= 30 and interest_rate < 16:
            corrected_interest_rate = 16.0

        monthly_installment = (loan_amount * (1 + (corrected_interest_rate/100) * tenure)) / (tenure * 12)

        return Response({
            'customer_id': customer_id,
            'approval': approval,
            'interest_rate': interest_rate,
            'corrected_interest_rate': corrected_interest_rate,
            'tenure': tenure,
            'monthly_installment': monthly_installment
        })

class CreateLoanView(APIView):
    def post(self, request):
        customer_id = request.data.get('customer_id')
        loan_amount = float(request.data.get('loan_amount'))
        interest_rate = float(request.data.get('interest_rate'))
        tenure = int(request.data.get('tenure'))

        customer = get_object_or_404(Customer, customer_id=customer_id)

        # Check eligibility
        loan_data = {
            'customer_id': customer_id,
            'loan_amount': loan_amount,
            'interest_rate': interest_rate,
            'tenure': tenure
        }
        eligibility_view = CheckEligibilityView()
        eligibility_response = eligibility_view.post(request)
        eligibility_data = eligibility_response.data

        if not eligibility_data['approval']:
            return Response({
                'loan_id': None,
                'customer_id': customer_id,
                'loan_approved': False,
                'message': 'Loan not approved due to eligibility criteria.',
                'monthly_installment': None
            })

        loan = Loan.objects.create(
            customer=customer,
            loan_amount=loan_amount,
            interest_rate=eligibility_data['corrected_interest_rate'],
            tenure=tenure,
            monthly_payment=eligibility_data['monthly_installment'],
            emis_paid_on_time=True,  # Assuming initial state
            loan_approved=True
        )

        return Response({
            'loan_id': loan.loan_id,
            'customer_id': customer_id,
            'loan_approved': True,
            'message': 'Loan Approved Successfully',
            'monthly_installment': eligibility_data['monthly_installment']
        })

class ViewLoanDetailView(APIView):
    def get(self, request, loan_id):
        loan = get_object_or_404(Loan, loan_id=loan_id)
        customer = loan.customer
        return Response({
            'loan_id': loan.loan_id,
            'customer': {
                'id': customer.customer_id,
                'first_name': customer.first_name,
                'last_name': customer.last_name,
                'phone_number': customer.phone_number,
                'age': customer.age
            },
            'loan_amount': loan.loan_amount,
            'interest_rate': loan.interest_rate,
            'monthly_installment': loan.monthly_payment,
            'tenure': loan.tenure
        })

class ViewCustomerLoansView(APIView):
    def get(self, request, customer_id):
        customer = get_object_or_404(Customer, customer_id=customer_id)
        loans = Loan.objects.filter(customer=customer)
        loan_list = []
        for loan in loans:
            repayments_left = (loan.tenure * 12)  # Assuming all EMIs pending
            loan_list.append({
                'loan_id': loan.loan_id,
                'loan_amount': loan.loan_amount,
                'interest_rate': loan.interest_rate,
                'monthly_installment': loan.monthly_payment,
                'repayments_left': repayments_left
            })
        return Response(loan_list)
