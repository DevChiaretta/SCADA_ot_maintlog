from rest_framework import viewsets
from rest_framework.decorators import action

from maintenance.models import Plant, Asset, AlarmEvent, WorkOrder
from .serializers import PlantSerializer, AssetSerializer, AlarmEventSerializer, WorkOrderSerializer
from maintenance.services.exports import export_workorders_csv


class PlantViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Plant.objects.all()
    serializer_class = PlantSerializer


class AssetViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Asset.objects.select_related("plant").all()
    serializer_class = AssetSerializer


class AlarmEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AlarmEvent.objects.select_related("plant", "asset").all()
    serializer_class = AlarmEventSerializer


class WorkOrderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = WorkOrder.objects.select_related("plant", "asset", "alarm", "assigned_to").all()
    serializer_class = WorkOrderSerializer


class ReportViewSet(viewsets.ViewSet):
    @action(detail=False, methods=["get"], url_path="workorders.csv")
    def workorders_csv(self, request):
        return export_workorders_csv(request)
