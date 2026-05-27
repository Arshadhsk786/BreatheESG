from django.db import models
from organizations.models import Organization, User

class DataSource(models.Model):
    SOURCE_TYPES = (
        ('SAP_CSV', 'SAP Export (CSV)'),
        ('UTILITY_CSV', 'Utility Portal (CSV)'),
        ('TRAVEL_API', 'Travel Data (API/JSON)'),
    )
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='data_sources')
    name = models.CharField(max_length=255)
    source_type = models.CharField(max_length=50, choices=SOURCE_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({self.source_type})"

class RawUpload(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('PROCESSED', 'Processed'),
        ('FAILED', 'Failed'),
    )
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='raw_uploads')
    data_source = models.ForeignKey(DataSource, on_delete=models.CASCADE, related_name='raw_uploads')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    # Using FileField for file uploads. For API payloads we might store them differently, 
    # but for this MVP we can treat JSON uploads as files too or add a text field.
    file = models.FileField(upload_to='uploads/%Y/%m/%d/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Upload {self.id} for {self.data_source.name} - {self.status}"
