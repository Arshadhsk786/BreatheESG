from decimal import Decimal, InvalidOperation
from .models import EmissionFactor, NormalizedEmissionRecord

class NormalizationService:
    @staticmethod
    def normalize_fuel(value, unit):
        # Example: Convert everything to Liters
        unit = unit.strip().lower()
        try:
            val = Decimal(value)
        except InvalidOperation:
            return Decimal('0'), unit

        if unit in ['gallons', 'gal']:
            return val * Decimal('3.78541'), 'liters'
        if unit in ['m3', 'cubic meters']:
            return val * Decimal('1000'), 'liters'
        return val, 'liters' # Default fallback

    @staticmethod
    def normalize_electricity(value, unit):
        # Convert to kWh
        unit = unit.strip().lower()
        try:
            val = Decimal(value)
        except InvalidOperation:
            return Decimal('0'), unit

        if unit in ['mwh', 'megawatt hours']:
            return val * Decimal('1000'), 'kwh'
        return val, 'kwh'
        
    @staticmethod
    def normalize_distance(value, unit):
        # Convert to km
        unit = unit.strip().lower()
        try:
            val = Decimal(value)
        except InvalidOperation:
            return Decimal('0'), unit

        if unit in ['miles', 'mi']:
            return val * Decimal('1.60934'), 'km'
        return val, 'km'

    @classmethod
    def calculate_co2e(cls, source_type, normalized_value, normalized_unit):
        # Try to find an emission factor
        # This is simplified for MVP. In reality, it depends on geography, year, etc.
        ef = EmissionFactor.objects.filter(source_type__iexact=source_type, unit__iexact=normalized_unit).first()
        if ef:
            return ef.co2e_per_unit * normalized_value, ef
        
        # Fallback dummy calculation if no EF exists for MVP purposes
        fallback_factors = {
            'fuel': Decimal('2.3'), # kg CO2e per liter
            'electricity': Decimal('0.4'), # kg CO2e per kwh
            'travel': Decimal('0.15'), # kg CO2e per km
        }
        
        factor = fallback_factors.get(source_type.lower(), Decimal('1.0'))
        return normalized_value * factor, None


class AnomalyDetectionService:
    @staticmethod
    def flag_suspicious_record(record_data):
        # record_data is a dict before saving
        is_suspicious = False
        reasons = []

        try:
            val = Decimal(record_data.get('original_value', 0))
            if val < 0:
                is_suspicious = True
                reasons.append("Negative value detected.")
            
            if record_data.get('source_type', '').lower() == 'electricity' and val > 1000000:
                is_suspicious = True
                reasons.append("Extremely high electricity usage (>1M).")
                
            if record_data.get('source_type', '').lower() == 'travel' and val == 0:
                is_suspicious = True
                reasons.append("Travel distance is zero or missing.")
        except:
            is_suspicious = True
            reasons.append("Could not parse original value.")

        return is_suspicious, "; ".join(reasons)
