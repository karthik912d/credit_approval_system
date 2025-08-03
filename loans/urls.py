from django.urls import path
from .views import LoanListView, CheckEligibilityView, CreateLoanView, ViewLoanDetailView, ViewCustomerLoansView

urlpatterns = [
    path('loans/', LoanListView.as_view()),
    path('check-eligibility/', CheckEligibilityView.as_view()),
    path('create-loan/', CreateLoanView.as_view()),
    path('view-loan/<str:loan_id>/', ViewLoanDetailView.as_view()),
    path('view-loans/<int:customer_id>/', ViewCustomerLoansView.as_view()),
]

