from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_url = reverse('calculator')
        self.calculation_list_url = reverse('calculation_list')


    def test_get_endpoint(self):
        """Test GET requests to the calculator API endpoint."""
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)  # Initial value


    def test_post_endpoint_add(self):
        """Test POST request for addition."""
        data = {'operation': 'add', 'num1': 5, 'num2': 3}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], '5.0 + 3.0 = 8.0')
        self.assertEqual(Calculation.objects.count(), 1)  # Verify saved to DB
        self.assertEqual(Calculation.objects.first().result, 8.0)

    def test_post_endpoint_subtract(self):
        """Test POST request for subtraction."""
        data = {'operation': 'subtract', 'num1': 10, 'num2': 4}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], '10.0 - 4.0 = 6.0')
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 6.0)

    def test_post_endpoint_multiply(self):
        """Test POST request for multiplication."""
        data = {'operation': 'multiply', 'num1': 6, 'num2': 7}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], '6.0 * 7.0 = 42.0')
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 42.0)

    def test_post_endpoint_divide(self):
        """Test POST request for division."""
        data = {'operation': 'divide', 'num1': 20, 'num2': 5}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], '20.0 / 5.0 = 4.0')
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 4.0)

    def test_post_endpoint_divide_by_zero(self):
        """Test POST request for division by zero."""
        data = {'operation': 'divide', 'num1': 10, 'num2': 0}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Division by zero is not allowed')
        self.assertEqual(Calculation.objects.count(), 0) #Check nothing was saved to database


    def test_post_endpoint_invalid_operation(self):
        """Test POST request with an invalid operation."""
        data = {'operation': 'invalid', 'num1': 5, 'num2': 3}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid operation')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_missing_parameters(self):
        """Test POST request with missing parameters."""
        data = {'operation': 'add', 'num1': 5}  # Missing num2
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing required parameters')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_invalid_number_format(self):
        """Test POST request with invalid number format."""
        data = {'operation': 'add', 'num1': 'abc', 'num2': 3}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid number format')
        self.assertEqual(Calculation.objects.count(), 0)


    def test_delete_endpoint(self):
        """Test DELETE request to clear the calculator state."""
        data = {'operation': 'add', 'num1': 5, 'num2': 3}
        self.client.post(self.calculator_url, data, format='json')

        response = self.client.delete(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Calculator state cleared. Result reset to 0.0')

        response = self.client.get(self.calculator_url)
        self.assertEqual(response.data['result'], 0.0)

    def test_calculation_list_api_view(self):
        """Test GET request to list all calculations."""
        Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        Calculation.objects.create(num1=20.0, num2=5.0, operation='-', result=15.0)

        response = self.client.get(self.calculation_list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertIsInstance(response.data, list)

        self.assertEqual(len(response.data), Calculation.objects.count())

        for i, calculation in enumerate(Calculation.objects.all()):
            self.assertEqual(response.data[i]['num1'], calculation.num1)
            self.assertEqual(response.data[i]['num2'], calculation.num2)
            self.assertEqual(response.data[i]['operation'], calculation.operation)
            self.assertEqual(response.data[i]['result'], calculation.result)