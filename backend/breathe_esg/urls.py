from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from django.conf import settings
from django.conf.urls.static import static

from organizations.views import CustomAuthToken
from ingestion.views import DataSourceViewSet, RawUploadViewSet
from emissions.views import EmissionFactorViewSet, NormalizedEmissionRecordViewSet
from reviews.views import ReviewDecisionViewSet
from audit.views import AuditLogViewSet

router = DefaultRouter()
router.register(r'data-sources', DataSourceViewSet, basename='data-source')
router.register(r'uploads', RawUploadViewSet, basename='upload')
router.register(r'emission-factors', EmissionFactorViewSet, basename='emission-factor')
router.register(r'records', NormalizedEmissionRecordViewSet, basename='record')
router.register(r'reviews', ReviewDecisionViewSet, basename='review')
router.register(r'audit-logs', AuditLogViewSet, basename='audit-log')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/login/', CustomAuthToken.as_view(), name='api_token_auth'),
    path('api/', include(router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
