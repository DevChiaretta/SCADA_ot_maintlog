from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random

from maintenance.models import Plant, Asset, AlarmEvent, WorkOrder


class Command(BaseCommand):
    help = "Seed demo data for SCADA OT MaintLog"

    def handle(self, *args, **options):
        random.seed(42)

        plant, _ = Plant.objects.get_or_create(
            code="PLT-01",
            defaults={"name": "Linea Estrusione", "location": "Reggio Emilia", "description": "Demo plant (fake data)"},
        )

        assets_data = [
            ("MTR-01", "Motore Nastro", "Siemens", "1LE1"),
            ("INV-01", "Inverter Linea", "Siemens", "G120C"),
            ("SEN-01", "Fotocellula Ingresso", "SICK", "W4"),
        ]

        assets = []
        for tag, name, vendor, model in assets_data:
            a, _ = Asset.objects.get_or_create(
                plant=plant,
                tag=tag,
                defaults={"name": name, "vendor": vendor, "model": model, "serial_number": f"SN-{tag}-DEMO"},
            )
            assets.append(a)

        AlarmEvent.objects.filter(plant=plant).delete()
        WorkOrder.objects.filter(plant=plant).delete()

        alarm_catalog = [
            ("E_STOP", "Emergency stop premuto", "TRIP"),
            ("MTR_OVR", "Sovraccarico motore nastro", "ALARM"),
            ("INV_FAULT", "Fault inverter", "TRIP"),
            ("SEN_DIRTY", "Sensore sporco / lettura instabile", "WARN"),
            ("TEMP_HIGH", "Temperatura quadro alta", "ALARM"),
            ("AIR_LOW", "Pressione aria bassa", "WARN"),
        ]

        now = timezone.now()
        alarms = []
        for i in range(20):
            code, msg, sev = random.choice(alarm_catalog)
            asset = random.choice(assets)
            ts = now - timedelta(minutes=5 * i)
            is_active = (i < 6)  # ultimi 6 attivi
            alarms.append(
                AlarmEvent(
                    plant=plant,
                    asset=asset,
                    ts=ts,
                    code=code,
                    message=msg,
                    severity=sev,
                    is_active=is_active,
                )
            )
        AlarmEvent.objects.bulk_create(alarms)

        # WorkOrders: alcune OPEN, alcune DONE
        wo_titles = [
            "Verifica fotocellula ingresso",
            "Controllo inverter - reset fault",
            "Sostituzione fusibile quadro",
            "Verifica cablaggio sensore",
            "Pulizia sensore e test",
            "Controllo termico ventilazione quadro",
            "Ispezione rulli nastro",
            "Test ripartenza post-emergency",
        ]

        created = []
        for i, title in enumerate(wo_titles):
            status = "OPEN" if i < 4 else "DONE"
            priority = random.choice(["LOW", "MED", "HIGH", "CRIT"])
            alarm_ref = AlarmEvent.objects.filter(plant=plant).order_by("-ts").first()

            wo = WorkOrder(
                plant=plant,
                asset=random.choice(assets),
                alarm=alarm_ref,
                title=title,
                description="Demo WO generato automaticamente.",
                status=status,
                priority=priority,
            )
            if status == "DONE":
                wo.started_at = now - timedelta(hours=3+i)
                wo.closed_at = now - timedelta(hours=1+i)
                wo.resolution_notes = "Risolto in demo. (fake)"
            created.append(wo)

        WorkOrder.objects.bulk_create(created)

        self.stdout.write(self.style.SUCCESS("Seed completato: 1 plant, 3 asset, 20 alarms, 8 workorders."))
