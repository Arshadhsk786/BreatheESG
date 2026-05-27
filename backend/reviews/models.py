from django.db import models
from organizations.models import User
from emissions.models import NormalizedEmissionRecord

class ReviewDecision(models.Model):
    ACTION_CHOICES = (
        ('APPROVE', 'Approve'),
        ('REJECT', 'Reject'),
        ('MODIFY', 'Modify'),
    )
    record = models.ForeignKey(NormalizedEmissionRecord, on_delete=models.CASCADE, related_name='review_decisions')
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} by {self.reviewer} on {self.record_id}"
