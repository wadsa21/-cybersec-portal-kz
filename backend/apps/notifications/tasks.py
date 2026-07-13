"""Background dispatch of notifications for new incidents/findings.

Real email/Telegram delivery is a later integration; for the MVP the task
resolves the matching preferences and logs the intended sends. It is safe to
call synchronously (eager) in tests.
"""
from __future__ import annotations

import logging

from celery import shared_task

from .models import NotificationPreference

logger = logging.getLogger(__name__)


def _dispatch(organization_id: int, severity: int, kind: str, title: str) -> int:
    field = "notify_incidents" if kind == "incident" else "notify_findings"
    prefs = NotificationPreference.objects.filter(
        organization_id=organization_id,
        is_active=True,
        min_severity__lte=severity,
        **{field: True},
    )
    sent = 0
    for pref in prefs:
        logger.info(
            "notify %s -> %s: [%s sev=%s] %s",
            pref.channel,
            pref.destination,
            kind,
            severity,
            title,
        )
        sent += 1
    return sent


@shared_task
def notify_incident(incident_id: int) -> int:
    from apps.incidents.models import Incident

    incident = Incident.objects.filter(id=incident_id).first()
    if incident is None:
        return 0
    return _dispatch(
        incident.organization_id, incident.severity, "incident", incident.title
    )


@shared_task
def notify_finding(finding_id: int) -> int:
    from apps.findings.models import Finding

    finding = Finding.objects.filter(id=finding_id).first()
    if finding is None:
        return 0
    return _dispatch(
        finding.organization_id, finding.severity, "finding", finding.title
    )
