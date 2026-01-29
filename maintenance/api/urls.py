from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PlantViewSet, AssetViewSet, AlarmEventViewSet, WorkOrderViewSet, ReportViewSet

router = DefaultRouter()
router.register(r"plants", PlantViewSet)
router.register(r"assets", AssetViewSet)
router.register(r"alarms", AlarmEventViewSet)
router.register(r"workorders", WorkOrderViewSet)
router.register(r"reports", ReportViewSet, basename="reports")

urlpatterns = [
    path("", include(router.urls)),
]
