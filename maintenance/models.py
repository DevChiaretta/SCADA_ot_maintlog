from django.db import models

from django.conf import settings
from django.db import models
from simple_history.models import HistoricalRecords


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="%(class)s_created"
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="%(class)s_updated"
    )

    class Meta:
        abstract = True


class Plant(TimeStampedModel):
    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=128)
    location = models.CharField(max_length=128, blank=True, default="")
    description = models.TextField(blank=True, default="")

    history = HistoricalRecords()

    def __str__(self):
        return f"{self.code} - {self.name}"


class Asset(TimeStampedModel):
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE, related_name="assets")
    tag = models.CharField(max_length=32)  # es. "MTR-01"
    name = models.CharField(max_length=128)
    vendor = models.CharField(max_length=128, blank=True, default="")
    model = models.CharField(max_length=128, blank=True, default="")
    serial_number = models.CharField(max_length=128, blank=True, default="")
    notes = models.TextField(blank=True, default="")

    history = HistoricalRecords()

    class Meta:
        unique_together = [("plant", "tag")]
        indexes = [models.Index(fields=["plant", "tag"])]

    def __str__(self):
        return f"{self.plant.code}/{self.tag} - {self.name}"


class AlarmEvent(TimeStampedModel):
    class Severity(models.TextChoices):
        INFO = "INFO", "Info"
        WARN = "WARN", "Warning"
        ALARM = "ALARM", "Alarm"
        TRIP = "TRIP", "Trip"

    plant = models.ForeignKey(Plant, on_delete=models.CASCADE, related_name="alarms")
    asset = models.ForeignKey(Asset, null=True, blank=True, on_delete=models.SET_NULL, related_name="alarms")

    ts = models.DateTimeField(help_text="Timestamp evento (anche simulato)")
    code = models.CharField(max_length=64)
    message = models.CharField(max_length=255)
    severity = models.CharField(max_length=8, choices=Severity.choices, default=Severity.ALARM)
    is_active = models.BooleanField(default=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    acknowledged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="ack_alarms"
    )

    history = HistoricalRecords()

    class Meta:
        indexes = [
            models.Index(fields=["plant", "ts"]),
            models.Index(fields=["severity", "is_active"]),
            models.Index(fields=["code"]),
        ]
        ordering = ["-ts"]

    def __str__(self):
        return f"{self.ts} [{self.severity}] {self.code} - {self.message}"


class SparePart(TimeStampedModel):
    sku = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    vendor = models.CharField(max_length=128, blank=True, default="")
    uom = models.CharField(max_length=16, default="pcs")
    stock_qty = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    history = HistoricalRecords()

    def __str__(self):
        return f"{self.sku} - {self.name}"


class WorkOrder(TimeStampedModel):
    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        IN_PROGRESS = "IN_PROGRESS", "In progress"
        DONE = "DONE", "Done"
        REJECTED = "REJECTED", "Rejected"

    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MED = "MED", "Medium"
        HIGH = "HIGH", "High"
        CRIT = "CRIT", "Critical"

    plant = models.ForeignKey(Plant, on_delete=models.CASCADE, related_name="workorders")
    asset = models.ForeignKey(Asset, null=True, blank=True, on_delete=models.SET_NULL, related_name="workorders")
    alarm = models.ForeignKey(AlarmEvent, null=True, blank=True, on_delete=models.SET_NULL, related_name="workorders")

    title = models.CharField(max_length=160)
    description = models.TextField(blank=True, default="")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN)
    priority = models.CharField(max_length=8, choices=Priority.choices, default=Priority.MED)

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="assigned_workorders"
    )

    started_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True, default="")

    history = HistoricalRecords()

    class Meta:
        indexes = [
            models.Index(fields=["plant", "status"]),
            models.Index(fields=["priority", "status"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"WO#{self.id} {self.status} - {self.title}"


class WorkOrderSparePart(models.Model):
    workorder = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="spares")
    part = models.ForeignKey(SparePart, on_delete=models.PROTECT, related_name="used_in")
    qty = models.DecimalField(max_digits=10, decimal_places=2, default=1)

    class Meta:
        unique_together = [("workorder", "part")]

    def __str__(self):
        return f"{self.workorder_id} -> {self.part.sku} x {self.qty}"


class Attachment(TimeStampedModel):
    workorder = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="attachments")
    filename = models.CharField(max_length=255)
    note = models.CharField(max_length=255, blank=True, default="")
    # demo: niente upload reale, solo metadati

    history = HistoricalRecords()

    def __str__(self):
        return self.filename
# Create your models here.
