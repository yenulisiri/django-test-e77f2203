from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    result = 0.0  # Store the current calculation result

    def get(self, request):
        """Retrieve the current result and display recent calculations."""
        calculations = Calculation.objects.all().order_by('-timestamp')[:5] #display recent calculations
        serializer = CalculationSerializer(calculations, many=True)
        return Response({'current_result': self.result, 'recent_calculations': serializer.data})

    def post(self, request):
        """Perform a calculation (add, subtract, multiply, divide, clear)."""
        operation = request.data.get('operation')
        
        if operation == 'clear':
            self.result = 0.0
            return Response({'message': 'Calculator cleared', 'current_result': self.result})

        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([num1, num2, operation]):
            return Response({'error': 'Missing parameters'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({'error': 'Invalid number format'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            if operation == 'add':
                result = num1 + num2
                operator = '+'
            elif operation == 'subtract':
                result = num1 - num2
                operator = '-'
            elif operation == 'multiply':
                result = num1 * num2
                operator = '*'
            elif operation == 'divide':
                if num2 == 0:
                    return Response({'error': 'Division by zero'}, status=status.HTTP_400_BAD_REQUEST)
                result = num1 / num2
                operator = '/'
            else:
                return Response({'error': 'Invalid operation'}, status=status.HTTP_400_BAD_REQUEST)

            self.result = result #Update global result variable

            calculation = Calculation(num1=num1, num2=num2, operation=operator, result=result)
            serializer = CalculationSerializer(calculation)

            calculation.save() # Save to the DB

            return Response({'result': result, 'message': f'{num1} {operator} {num2} = {result}', 'current_result': self.result}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)