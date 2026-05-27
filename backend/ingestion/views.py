from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser
from .models import DataSource, RawUpload
from .serializers import DataSourceSerializer, RawUploadSerializer
from .services import IngestionService

class DataSourceViewSet(viewsets.ModelViewSet):
    serializer_class = DataSourceSerializer

    def get_queryset(self):
        return DataSource.objects.filter(organization=self.request.user.organization)

    def perform_create(self, serializer):
        serializer.save(organization=self.request.user.organization)

class RawUploadViewSet(viewsets.ModelViewSet):
    serializer_class = RawUploadSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        return RawUpload.objects.filter(organization=self.request.user.organization)

    def perform_create(self, serializer):
        upload = serializer.save(
            organization=self.request.user.organization,
            uploaded_by=self.request.user,
            status='PENDING'
        )
        # In a real app with large files, we'd trigger a Celery task here.
        # For MVP, we process synchronously.
        IngestionService.process_upload(upload.id)
