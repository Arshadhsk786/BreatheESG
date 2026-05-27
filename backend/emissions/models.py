from django.db import models
from organizations.models import Organization
from ingestion.models import RawUpload

class EmissionFactor(models.Model):
    # This could be scoped to an organization or global. Keeping it global/system-level for MVP.
    source_type = models.CharField(max_length=50) # e.g., 'ELECTRICITY', 'FLIGHT'
    unit = models.CharField(max_length=20) # e.g., 'kWh', 'km'
    co2e_per_unit = models.DecimalField(max_digits=12, decimal_places=6)
    description = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.source_type} ({self.unit}) -> {self.co2e_per_unit} CO2e"

class NormalizedEmissionRecord(models.Model):
    SCOPE_CHOICES = (
        ('SCOPE_1', 'Scope 1'),
        ('SCOPE_2', 'Scope 2'),
        ('SCOPE_3', 'Scope 3'),
    )
    APPROVAL_CHOICES = (
        ('PENDING', 'Pending Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='emission_records')
    upload = models.ForeignKey(RawUpload, on_delete=models.CASCADE, related_name='records')
    
    # Core Data
    source_type = models.CharField(max_length=100) # e.g. Fuel, Electricity, Travel
    scope_category = models.CharField(max_length=20, choices=SCOPE_CHOICES)
    
    # Values
    original_value = models.DecimalField(max_digits=15, decimal_places=4)
    original_unit = models.CharField(max_length=50)
    
    normalized_value = models.DecimalField(max_digits=15, decimal_places=4)
    normalized_unit = models.CharField(max_length=50)
    
    emission_factor = models.ForeignKey(EmissionFactor, on_delete=models.SET_NULL, null=True, blank=True)
    co2e_value = models.DecimalField(max_digits=15, decimal_places=4, help_text="Total CO2 equivalent")
    
    # Lineage / Traceability
    source_reference = models.CharField(max_length=255, help_text="Original row ID, meter number, etc.")
    
    # Review / Audit
    suspicious_flag = models.BooleanField(default=False)
    suspicious_reason = models.TextField(blank=True, null=True)
    approval_status = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default='PENDING')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Record {self.id} - {self.co2e_value} CO2e ({self.approval_status})"
