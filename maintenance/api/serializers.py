from rest_framework import serializers
from maintenance.models import Plant, Asset, AlarmEvent, WorkOrder, SparePart, WorkOrderSparePart, Attachment


class PlantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plant
        fields = ["id", "code", "name", "location", "description"]


class AssetSerializer(serializers.ModelSerializer):
    plant = PlantSerializer(read_only=True)
    plant_id = serializers.PrimaryKeyRelatedField(source="plant", queryset=Plant.objects.all(), write_only=True)

    class Meta:
        model = Asset
        fields = ["id", "plant", "plant_id", "tag", "name", "vendor", "model", "serial_number", "notes"]


class AlarmEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlarmEvent
        fields = [
            "id", "plant", "asset", "ts", "code", "message",
            "severity", "is_active", "acknowledged_at", "acknowledged_by"
        ]
        read_only_fields = ["acknowledged_at", "acknowledged_by"]


class WorkOrderSparePartSerializer(serializers.ModelSerializer):
    part_name = serializers.CharField(source="part.name", read_only=True)
    part_sku = serializers.CharField(source="part.sku", read_only=True)

    class Meta:
        model = WorkOrderSparePart
        fields = ["id", "part", "part_sku", "part_name", "qty"]


class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = ["id", "filename", "note", "created_at"]


class WorkOrderSerializer(serializers.ModelSerializer):
    spares = WorkOrderSparePartSerializer(many=True, read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = WorkOrder
        fields = [
            "id", "plant", "asset", "alarm",
            "title", "description", "status", "priority",
            "assigned_to", "started_at", "closed_at", "resolution_notes",
            "created_at", "updated_at",
            "spares", "attachments",
        ]
