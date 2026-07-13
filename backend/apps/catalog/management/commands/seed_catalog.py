from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.catalog.models import ServiceCatalogItem, ServiceKind, ServiceLevel

ITEMS = [
    dict(
        kind=ServiceKind.AUDIT,
        level=ServiceLevel.NONE,
        name="Разовый аудит ИБ",
        description="Единоразовая оценка защищённости выбранного периметра.",
    ),
    dict(
        kind=ServiceKind.PENTEST,
        level=ServiceLevel.NONE,
        name="Пентест",
        description="Тестирование на проникновение по согласованному окну и периметру.",
    ),
    dict(
        kind=ServiceKind.SOC,
        level=ServiceLevel.BASIC,
        name="Мониторинг SOC — базовый",
        description="Круглосуточный мониторинг событий ИБ, базовый уровень SLA.",
    ),
    dict(
        kind=ServiceKind.SOC,
        level=ServiceLevel.EXTENDED,
        name="Мониторинг SOC — расширенный",
        description="Расширенный мониторинг с приоритетным SLA и разбором инцидентов.",
    ),
]


class Command(BaseCommand):
    help = "Seed the service catalog with default items."

    def handle(self, *args, **options):
        created = 0
        for item in ITEMS:
            _, was_created = ServiceCatalogItem.objects.get_or_create(
                kind=item["kind"], level=item["level"], defaults=item
            )
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(f"Catalog seeded ({created} new)."))
