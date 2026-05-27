from rest_framework import serializers
from .models import ReviewDecision

class ReviewDecisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewDecision
        fields = '__all__'
        read_only_fields = ['reviewer', 'created_at']

class SubmitReviewSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=ReviewDecision.ACTION_CHOICES)
    notes = serializers.CharField(required=False, allow_blank=True)
