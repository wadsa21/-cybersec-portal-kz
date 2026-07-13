from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.compliance.models import ComplianceRequirement, Standard

# Representative checklist derived from the RK Unified Requirements (ЕТ, пост. №832).
# Codes/titles are a starting set for the MVP and can be refined by the provider.
REQUIREMENTS = [
    ("ЕТ-1.1", "Политика информационной безопасности утверждена и актуальна"),
    ("ЕТ-1.2", "Назначены ответственные за обеспечение ИБ"),
    ("ЕТ-2.1", "Ведётся каталог угроз информационной безопасности"),
    ("ЕТ-2.2", "Проводится регулярная переоценка рисков ИБ по нацстандартам"),
    ("ЕТ-3.1", "Определён и поддерживается перечень активов (периметр)"),
    ("ЕТ-3.2", "Классификация активов по критичности выполнена"),
    ("ЕТ-4.1", "Обеспечен мониторинг событий ИБ (собственный SOC или услуга)"),
    ("ЕТ-4.2", "Установлены сроки реагирования (SLA) на инциденты ИБ"),
    ("ЕТ-5.1", "Проводятся испытания на соответствие требованиям ИБ"),
    ("ЕТ-5.2", "Результаты аудита ИБ предоставляются уполномоченному органу"),
    ("ЕТ-6.1", "Управление уязвимостями: учёт, приоритизация, устранение"),
    ("ЕТ-6.2", "Ведётся защита персональных данных согласно закону РК"),
]


class Command(BaseCommand):
    help = "Seed the KZ ЕТ compliance requirements catalog."

    def handle(self, *args, **options):
        created = 0
        for i, (code, title) in enumerate(REQUIREMENTS, start=1):
            _, was_created = ComplianceRequirement.objects.get_or_create(
                standard=Standard.KZ_ET,
                code=code,
                defaults={"title": title, "ordering": i},
            )
            created += int(was_created)
        self.stdout.write(
            self.style.SUCCESS(f"Compliance requirements seeded ({created} new).")
        )
