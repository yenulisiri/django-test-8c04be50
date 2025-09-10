from django.urls import path
from . import views

urlpatterns = [
    path('calculate/', views.CalculatorAPIView.as_view(), name='calculator'),
    path('calculations/', views.CalculationListAPIView.as_view(), name='calculation_list'),
]