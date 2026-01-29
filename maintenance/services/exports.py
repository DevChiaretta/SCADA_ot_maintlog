import csv
from django.http import StreamingHttpResponse
from django.utils.dateparse import parse_datetime
from maintenance.models import WorkOrder


class Echo:
    def write(self, value):
        return value


def export_workorders_csv(request):
    qs = WorkOrder.objects.select_related("plant", "asset", "assigned_to").all().order_by("-created_at")

    plant = request.GET.get("plant")
    status_ = request.GET.get("status")
    dt_from = request.GET.get("from")
    dt_to = request.GET.get("to")

    if plant:
        qs = qs.filter(plant_id=int(plant))
    if status_:
        qs = qs.filter(status=status_)
    if dt_from:
        parsed = parse_datetime(dt_from)
        if parsed:
            qs = qs.filter(created_at__gte=parsed)
    if dt_to:
        parsed = parse_datetime(dt_to)
        if parsed:
            qs = qs.filter(created_at__lte=parsed)

    header = ["id", "plant", "asset", "status", "priority", "title", "assigned_to", "created_at", "closed_at"]

    def row_iter():
        yield header
        for wo in qs.iterator():
            yield [
                wo.id,
                wo.plant.code if wo.plant else "",
                wo.asset.tag if wo.asset else "",
                wo.status,
                wo.priority,
                wo.title,
                wo.assigned_to.username if wo.assigned_to else "",
                wo.created_at.isoformat(),
                wo.closed_at.isoformat() if wo.closed_at else "",
            ]

    pseudo_buffer = Echo()
    writer = csv.writer(pseudo_buffer)

    response = StreamingHttpResponse((writer.writerow(r) for r in row_iter()), content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="workorders.csv"'
    return response
