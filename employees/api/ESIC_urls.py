from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .ESICForm_views import ESICFormViewSet

router = DefaultRouter()
router.register(r'esic-forms', ESICFormViewSet, basename='esic-forms')

# Automatically includes:
# GET/POST    -> /esic-forms/
# GET/PUT/DEL -> /esic-forms/{th_urid}/
# GET         -> /esic-forms/{th_urid}/download/
# POST        -> /esic-forms/bulk-upload-zip/

urlpatterns = [
    path('', include(router.urls)),
]