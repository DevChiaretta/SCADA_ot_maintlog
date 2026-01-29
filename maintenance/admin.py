from django.contrib import admin
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import (
    Plant, Asset, AlarmEvent, WorkOrder, SparePart,
    WorkOrderSparePart, Attachment
)

class AssetInline(admin.TabularInline):
    model = Asset
    extra = 0

@admin.register(Plant)
class PlantAdmin(SimpleHistoryAdmin):
    list_display = ("code", "name", "location", "updated_at")
    search_fields = ("code", "name", "location")
    inlines = [AssetInline]

@admin.register(Asset)
class AssetAdmin(SimpleHistoryAdmin):
    list_display = ("plant", "tag", "name", "vendor", "model")
    list_filter = ("plant",)
    search_fields = ("tag", "name", "vendor", "model", "serial_number")

@admin.register(AlarmEvent)
class AlarmAdmin(SimpleHistoryAdmin):
    list_display = ("ts", "plant", "asset", "severity", "code", "is_active")
    list_filter = ("plant", "severity", "is_active")
    search_fields = ("code", "message", "asset__tag", "asset__name")
    ordering = ("-ts",)

class WorkOrderSpareInline(admin.TabularInline):
    model = WorkOrderSparePart
    extra = 0
    autocomplete_fields = ("part",)

class AttachmentInline(admin.TabularInline):
    model = Attachment
    extra = 0

@admin.register(SparePart)
class SparePartAdmin(SimpleHistoryAdmin):
    list_display = ("sku", "name", "vendor", "stock_qty", "uom")
    search_fields = ("sku", "name", "vendor")
    list_filter = ("vendor",)

@admin.register(WorkOrder)
class WorkOrderAdmin(SimpleHistoryAdmin):
    list_display = ("id", "status", "priority", "plant", "asset", "assigned_to", "created_at", "closed_at")
    list_filter = ("status", "priority", "plant")
    search_fields = ("title", "description", "asset__tag", "asset__name", "alarm__code")
    autocomplete_fields = ("plant", "asset", "alarm", "assigned_to")
    inlines = [WorkOrderSpareInline, AttachmentInline]

# Register your models here.
