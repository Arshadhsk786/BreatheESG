from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import EmissionFactor, NormalizedEmissionRecord
from .serializers import EmissionFactorSerializer, NormalizedEmissionRecordSerializer

class EmissionFactorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = EmissionFactor.objects.all()
    serializer_class = EmissionFactorSerializer

class NormalizedEmissionRecordViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NormalizedEmissionRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['source_type', 'scope_category', 'approval_status', 'suspicious_flag']
    search_fields = ['source_reference', 'suspicious_reason']
    ordering_fields = ['created_at', 'co2e_value']
    ordering = ['-created_at']

    def get_queryset(self):
        return NormalizedEmissionRecord.objects.filter(organization=self.request.user.organization)
