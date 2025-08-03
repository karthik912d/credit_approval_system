from django.urls import path
from .views import LoanListView

urlpatterns = [
    path('loans/', LoanListView.as_view(), name='loan-list'),
]
