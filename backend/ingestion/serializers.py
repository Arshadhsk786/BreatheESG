from rest_framework import serializers
from .models import DataSource, RawUpload

class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = '__all__'

class RawUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = RawUpload
        fields = '__all__'
        read_only_fields = ['organization', 'uploaded_by', 'status', 'error_message']
