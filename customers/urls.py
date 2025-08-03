from django.urls import path
from .views import CustomerListView, RegisterCustomerView

urlpatterns = [
    path('customers/', CustomerListView.as_view()),
    path('register/', RegisterCustomerView.as_view()),
]
