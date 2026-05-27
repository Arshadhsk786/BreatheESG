from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ReviewDecision
from .serializers import ReviewDecisionSerializer, SubmitReviewSerializer
from .services import ReviewService
from emissions.models import NormalizedEmissionRecord

class ReviewDecisionViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewDecisionSerializer

    def get_queryset(self):
        # Allow seeing decisions for records in the user's organization
        return ReviewDecision.objects.filter(record__organization=self.request.user.organization)

    @action(detail=False, methods=['post'])
    def submit(self, request):
        serializer = SubmitReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        record_id = request.data.get('record_id')
        if not record_id:
            return Response({"error": "record_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify organization
        if not NormalizedEmissionRecord.objects.filter(id=record_id, organization=request.user.organization).exists():
            return Response({"error": "Record not found."}, status=status.HTTP_404_NOT_FOUND)

        decision = ReviewService.submit_decision(
            record_id=record_id,
            reviewer=request.user,
            action=serializer.validated_data['action'],
            notes=serializer.validated_data.get('notes', '')
        )
        
        return Response(ReviewDecisionSerializer(decision).data, status=status.HTTP_201_CREATED)
