from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')

    def test_get_endpoint(self):
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('current_result', response.data)
        self.assertIn('recent_calculations', response.data)

    def test_post_endpoint_addition(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)
        self.assertEqual(response.data['message'], '10.0 + 5.0 = 15.0')
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_subtraction(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(response.data['message'], '10.0 - 5.0 = 5.0')
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_multiplication(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 50.0)
        self.assertEqual(response.data['message'], '10.0 * 5.0 = 50.0')
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_division(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 2.0)
        self.assertEqual(response.data['message'], '10.0 / 5.0 = 2.0')
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_division_by_zero(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Division by zero')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_clear(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        self.client.post(self.calculate_url, data, format='json')

        data = {'operation': 'clear'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Calculator cleared')
        self.assertEqual(response.data['current_result'], 0.0)
        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.data['current_result'], 0.0)

    def test_post_endpoint_invalid_operation(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'invalid'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid operation')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_missing_parameters(self):
        data = {'num1': 10.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing parameters')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_invalid_number_format(self):
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid number format')
        self.assertEqual(Calculation.objects.count(), 0)

    def test_current_result_persistence(self):
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        initial_result = response.data['current_result']

        data = {'num1': initial_result, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        new_result = response.data['current_result']
        self.assertEqual(new_result, 30.0)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data['current_result'], 30.0)

    def test_recent_calculations_display(self):
        for i in range(6):  # Create 6 calculations, so we can verify only 5 are shown
            data = {'num1': i, 'num2': 1.0, 'operation': 'add'}
            self.client.post(self.calculate_url, data, format='json')

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        recent_calculations = get_response.data['recent_calculations']
        self.assertEqual(len(recent_calculations), 5)

        self.assertEqual(recent_calculations[0]['num1'], 5.0)
        self.assertEqual(recent_calculations[1]['num1'], 4.0)
        self.assertEqual(recent_calculations[2]['num1'], 3.0)
        self.assertEqual(recent_calculations[3]['num1'], 2.0)
        self.assertEqual(recent_calculations[4]['num1'], 1.0)

    def test_float_precision(self):
        data = {'num1': 1.0, 'num2': 0.1, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 1.1)

    def test_get_request_returns_current_result(self):
        data = {'num1': 5.0, 'num2': 3.0, 'operation': 'add'}
        self.client.post(self.calculate_url, data, format='json')
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 8.0)