from django.db import models
from organizations.models import User
from emissions.models import NormalizedEmissionRecord

class AuditLog(models.Model):
    record = models.ForeignKey(NormalizedEmissionRecord, on_delete=models.CASCADE, related_name='audit_logs')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=50) # e.g. CREATED, EDITED, APPROVED, REJECTED
    
    # Store before and after states as JSON
    changes = models.JSONField(blank=True, null=True)
    
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} on {self.record_id} at {self.timestamp}"
