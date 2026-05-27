import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'breathe_esg.settings')
django.setup()

from organizations.models import Organization, User
from ingestion.models import DataSource
from emissions.models import EmissionFactor

def run():
    print("Seeding database...")
    org, _ = Organization.objects.get_or_create(name="Acme Corp")
    print(f"Created Org: {org.name}")
    
    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser("admin", "admin@acme.com", "password", organization=org, role="ADMIN")
        print("Created Superuser: admin / password")
        
    if not User.objects.filter(username="analyst").exists():
        user = User.objects.create_user("analyst", "analyst@acme.com", "password", organization=org, role="ANALYST")
        print("Created Analyst: analyst / password")

    DataSource.objects.get_or_create(organization=org, name="SAP Global Fuel Export", source_type="SAP_CSV")
    DataSource.objects.get_or_create(organization=org, name="ConEd Utility Data", source_type="UTILITY_CSV")
    DataSource.objects.get_or_create(organization=org, name="Navan Travel API Sync", source_type="TRAVEL_API")
    print("Created Data Sources.")
    
    EmissionFactor.objects.get_or_create(source_type="fuel", unit="liters", defaults={'co2e_per_unit': '2.31'})
    EmissionFactor.objects.get_or_create(source_type="electricity", unit="kwh", defaults={'co2e_per_unit': '0.45'})
    EmissionFactor.objects.get_or_create(source_type="travel", unit="km", defaults={'co2e_per_unit': '0.15'})
    print("Created Emission Factors.")

if __name__ == '__main__':
    run()
