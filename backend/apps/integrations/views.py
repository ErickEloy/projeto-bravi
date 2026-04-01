from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import ProductivityTipService


class ProductivityTipView(APIView):
    """
    GET /api/integrations/tips/

    Returns a random motivational / productivity quote.
    Delegates to ProductivityTipService (thin view).
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        service = ProductivityTipService()
        tip = service.get_tip()
        return Response(tip)
