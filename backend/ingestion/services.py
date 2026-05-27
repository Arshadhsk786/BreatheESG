import csv
import json
from decimal import Decimal
from django.core.files.storage import default_storage
from emissions.models import NormalizedEmissionRecord
from emissions.services import NormalizationService, AnomalyDetectionService
from .models import RawUpload

class IngestionService:
    @classmethod
    def process_upload(cls, upload_id):
        upload = RawUpload.objects.get(id=upload_id)
        source_type = upload.data_source.source_type
        
        try:
            with upload.file.open('r') as f:
                if source_type == 'SAP_CSV':
                    # Need to read as text if it's opened as bytes by default
                    content = f.read()
                    if isinstance(content, bytes):
                        content = content.decode('utf-8')
                    cls._parse_sap_csv(upload, content)
                elif source_type == 'UTILITY_CSV':
                    content = f.read()
                    if isinstance(content, bytes):
                        content = content.decode('utf-8')
                    cls._parse_utility_csv(upload, content)
                elif source_type == 'TRAVEL_API':
                    content = f.read()
                    if isinstance(content, bytes):
                        content = content.decode('utf-8')
                    cls._parse_travel_json(upload, content)
            
            upload.status = 'PROCESSED'
            upload.save()
        except Exception as e:
            upload.status = 'FAILED'
            upload.error_message = str(e)
            upload.save()

    @classmethod
    def _parse_sap_csv(cls, upload, content):
        # Expected SAP Columns (German headers sometimes):
        # PlantCode, Material, Menge (Quantity), Einheit (Unit), Date
        reader = csv.DictReader(content.splitlines())
        records = []
        for i, row in enumerate(reader):
            val = row.get('Menge', 0)
            unit = row.get('Einheit', 'liters')
            
            norm_val, norm_unit = NormalizationService.normalize_fuel(val, unit)
            co2e, ef = NormalizationService.calculate_co2e('fuel', norm_val, norm_unit)
            
            record_data = {
                'original_value': val,
                'source_type': 'fuel'
            }
            is_suspicious, reason = AnomalyDetectionService.flag_suspicious_record(record_data)
            
            records.append(NormalizedEmissionRecord(
                organization=upload.organization,
                upload=upload,
                source_type='Fuel',
                scope_category='SCOPE_1',
                original_value=Decimal(val) if val else Decimal('0'),
                original_unit=unit,
                normalized_value=norm_val,
                normalized_unit=norm_unit,
                emission_factor=ef,
                co2e_value=co2e,
                source_reference=f"SAP_ROW_{i}",
                suspicious_flag=is_suspicious,
                suspicious_reason=reason
            ))
        NormalizedEmissionRecord.objects.bulk_create(records)

    @classmethod
    def _parse_utility_csv(cls, upload, content):
        # Expected Utility Columns:
        # MeterID, BillingPeriod, Usage, Unit
        reader = csv.DictReader(content.splitlines())
        records = []
        for i, row in enumerate(reader):
            val = row.get('Usage', 0)
            unit = row.get('Unit', 'kWh')
            
            norm_val, norm_unit = NormalizationService.normalize_electricity(val, unit)
            co2e, ef = NormalizationService.calculate_co2e('electricity', norm_val, norm_unit)
            
            record_data = {
                'original_value': val,
                'source_type': 'electricity'
            }
            is_suspicious, reason = AnomalyDetectionService.flag_suspicious_record(record_data)
            
            records.append(NormalizedEmissionRecord(
                organization=upload.organization,
                upload=upload,
                source_type='Electricity',
                scope_category='SCOPE_2',
                original_value=Decimal(val) if val else Decimal('0'),
                original_unit=unit,
                normalized_value=norm_val,
                normalized_unit=norm_unit,
                emission_factor=ef,
                co2e_value=co2e,
                source_reference=row.get('MeterID', f"UTIL_{i}"),
                suspicious_flag=is_suspicious,
                suspicious_reason=reason
            ))
        NormalizedEmissionRecord.objects.bulk_create(records)

    @classmethod
    def _parse_travel_json(cls, upload, content):
        # Expected JSON: [{"flight_id": "...", "distance": 500, "unit": "km", "type": "flight"}, ...]
        data = json.loads(content)
        records = []
        for i, item in enumerate(data):
            val = item.get('distance', 0)
            unit = item.get('unit', 'km')
            
            norm_val, norm_unit = NormalizationService.normalize_distance(val, unit)
            co2e, ef = NormalizationService.calculate_co2e('travel', norm_val, norm_unit)
            
            record_data = {
                'original_value': val,
                'source_type': 'travel'
            }
            is_suspicious, reason = AnomalyDetectionService.flag_suspicious_record(record_data)
            
            # Missing airport code check
            if 'origin_airport' not in item or 'dest_airport' not in item:
                is_suspicious = True
                reason = reason + "; Missing airport codes." if reason else "Missing airport codes."

            records.append(NormalizedEmissionRecord(
                organization=upload.organization,
                upload=upload,
                source_type='Travel',
                scope_category='SCOPE_3',
                original_value=Decimal(val) if val else Decimal('0'),
                original_unit=unit,
                normalized_value=norm_val,
                normalized_unit=norm_unit,
                emission_factor=ef,
                co2e_value=co2e,
                source_reference=item.get('flight_id', f"TRV_{i}"),
                suspicious_flag=is_suspicious,
                suspicious_reason=reason
            ))
        NormalizedEmissionRecord.objects.bulk_create(records)
