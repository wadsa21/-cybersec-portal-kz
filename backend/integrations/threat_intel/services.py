"""Read-only CVE/NVD enrichment.

MVP returns a deterministic stub so the portal can show CVE context without a
live NVD dependency. Swap `enrich_cve` for a cached NVD client later. This is
enrichment only — it never modifies findings.
"""
from __future__ import annotations

import re

CVE_RE = re.compile(r"^CVE-\d{4}-\d{4,7}$", re.IGNORECASE)


def enrich_cve(cve_id: str) -> dict | None:
    cve_id = (cve_id or "").strip().upper()
    if not CVE_RE.match(cve_id):
        return None
    # Stubbed reference data (replace with cached NVD lookup).
    return {
        "cve_id": cve_id,
        "source": "stub",
        "url": f"https://nvd.nist.gov/vuln/detail/{cve_id}",
        "summary": f"Reference details for {cve_id} are available at NVD.",
    }
