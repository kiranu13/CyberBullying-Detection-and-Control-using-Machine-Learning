"""
Views for ML inference API endpoints.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, permissions
from .services import analyze_comment_toxicity


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def analyze_text_view(request):
    """
    Analyze text for toxicity (testing endpoint).
    
    POST /api/ml/analyze/
    Body: {"text": "comment text"}
    """
    text = request.data.get('text', '')
    
    if not text:
        return Response(
            {'error': 'Text field is required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        result = analyze_comment_toxicity(text)
        return Response(result, status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {'error': f'Error analyzing text: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

