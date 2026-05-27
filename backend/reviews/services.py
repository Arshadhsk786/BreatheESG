import json
from audit.models import AuditLog
from reviews.models import ReviewDecision
from emissions.models import NormalizedEmissionRecord

class ReviewService:
    @classmethod
    def submit_decision(cls, record_id, reviewer, action, notes=""):
        record = NormalizedEmissionRecord.objects.get(id=record_id)
        
        # Capture before state
        before_state = {
            'approval_status': record.approval_status,
            'suspicious_flag': record.suspicious_flag,
            'co2e_value': str(record.co2e_value)
        }
        
        decision = ReviewDecision.objects.create(
            record=record,
            reviewer=reviewer,
            action=action,
            notes=notes
        )
        
        if action == 'APPROVE':
            record.approval_status = 'APPROVED'
            record.suspicious_flag = False
        elif action == 'REJECT':
            record.approval_status = 'REJECTED'
        # MODIFY could be handled separately, maybe with a different payload
        
        record.save()
        
        # Capture after state
        after_state = {
            'approval_status': record.approval_status,
            'suspicious_flag': record.suspicious_flag,
            'co2e_value': str(record.co2e_value)
        }
        
        # Create Audit Log
        AuditLog.objects.create(
            record=record,
            user=reviewer,
            action=f"REVIEW_{action}",
            changes=json.dumps({
                'before': before_state,
                'after': after_state,
                'notes': notes
            })
        )
        
        return decision
