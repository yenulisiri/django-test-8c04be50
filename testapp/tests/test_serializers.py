from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        """Test serializer with valid data."""
        data = {
            'num1': 7.0,
            'num2': 3.0,
            'operation': '+',
            'result': 10.0
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())


    def test_serializer_invalid_data(self):
        """Test serializer with invalid data (e.g., missing fields)."""
        data = {
            'num1': 5.0,
            'num2': 2.0,
            'result': 7.0
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)