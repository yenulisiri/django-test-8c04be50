from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    """
    API endpoint for performing calculations.
    """
    result = 0.0 # Store the current result

    def get(self, request):
        """
        Gets the current result.
        """
        return Response({"result": self.result}, status=status.HTTP_200_OK)

    def post(self, request):
        """
        Performs a calculation based on the provided operation.
        """
        operation = request.data.get('operation')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([operation, num1, num2]):
            return Response({"error": "Missing required parameters"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({"error": "Invalid number format"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            if operation == 'add':
                result = num1 + num2
                op_symbol = "+"
            elif operation == 'subtract':
                result = num1 - num2
                op_symbol = "-"
            elif operation == 'multiply':
                result = num1 * num2
                op_symbol = "*"
            elif operation == 'divide':
                if num2 == 0:
                    return Response({"error": "Division by zero is not allowed"}, status=status.HTTP_400_BAD_REQUEST)
                result = num1 / num2
                op_symbol = "/"
            else:
                return Response({"error": "Invalid operation"}, status=status.HTTP_400_BAD_REQUEST)

            self.result = result  # Update the current result

            calculation_data = {'num1': num1, 'num2': num2, 'operation': op_symbol, 'result': result}
            serializer = CalculationSerializer(data=calculation_data)

            if serializer.is_valid():
                serializer.save()
                return Response({"result": f"{num1} {op_symbol} {num2} = {result}"}, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request):
         """
         Clears the calculator state by resetting the stored result to 0.0.
         """
         self.result = 0.0
         return Response({"message": "Calculator state cleared. Result reset to 0.0"}, status=status.HTTP_200_OK)

class CalculationListAPIView(APIView):
    """
    API endpoint to list all calculations.
    """
    def get(self, request):
        """
        Lists all calculation records.
        """
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)