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
        self.valid_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': '+',
            'result': 15.0
        }
        self.invalid_data = {
            'num1': 'abc',
            'num2': 5.0,
            'operation': '+',
            'result': 15.0
        }
        self.calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='+',
            result=15.0
        )

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['num1'], 10.0)
        self.assertEqual(validated_data['num2'], 5.0)
        self.assertEqual(validated_data['operation'], '+')
        self.assertEqual(validated_data['result'], 15.0)
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 10.0)

    def test_serializer_invalid_data(self):
        serializer = CalculationSerializer(data=self.invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)

    def test_serializer_representation(self):
        serializer = CalculationSerializer(self.calculation)
        representation = serializer.data
        self.assertEqual(representation['num1'], 10.0)
        self.assertEqual(representation['num2'], 5.0)
        self.assertEqual(representation['operation'], '+')
        self.assertEqual(representation['result'], 15.0)