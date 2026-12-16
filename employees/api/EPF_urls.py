from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .EPFForm_views import EPFFormViewSet

router = DefaultRouter()
router.register(r'epf-forms', EPFFormViewSet, basename='epf-forms')

# Automatically includes:
# GET/POST    -> /epf-forms/
# GET/PUT/DEL -> /epf-forms/{th_urid}/
# GET         -> /epf-forms/{th_urid}/download/
# POST        -> /epf-forms/bulk-upload-zip/

urlpatterns = [
    path('', include(router.urls)),
]