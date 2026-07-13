export type Role = "org_admin" | "security_manager" | "viewer";

export interface Organization {
  id: number;
  name: string;
  bin: string;
  is_active: boolean;
  my_role: Role | null;
  created_at: string;
}

export interface Asset {
  id: number;
  organization: number;
  kind: "domain" | "ip_range" | "system";
  value: string;
  criticality: number;
  description: string;
  created_at: string;
}

export interface CatalogItem {
  id: number;
  kind: "audit" | "pentest" | "soc";
  level: "none" | "basic" | "extended";
  name: string;
  description: string;
  is_active: boolean;
}

export interface ServiceOrder {
  id: number;
  organization: number;
  catalog_item: number;
  catalog_item_name: string;
  scope: number[];
  status: "submitted" | "approved" | "in_progress" | "report_ready" | "rejected";
  requested_window_start: string | null;
  requested_window_end: string | null;
  note: string;
  created_at: string;
}

export interface Finding {
  id: number;
  organization: number;
  asset: number;
  asset_value: string;
  title: string;
  description: string;
  remediation: string;
  cvss_score: string | null;
  cve_id: string;
  severity: number;
  severity_label: string;
  status: string;
  client_status: "open" | "in_progress" | "remediated_pending_retest" | "risk_accepted";
  due_date: string | null;
  evidence: { id: number; label: string; note: string; file: string | null }[];
  comments: { id: number; body: string; author_name: string; created_at: string }[];
  created_at: string;
}

export interface Incident {
  id: number;
  organization: number;
  asset: number | null;
  asset_value: string | null;
  source: string;
  title: string;
  description: string;
  severity: number;
  severity_label: string;
  status: "new" | "acknowledged" | "resolved" | "false_positive";
  sla_due_at: string | null;
  sla_breached: boolean;
  created_at: string;
}

export interface ComplianceStatus {
  id: number;
  organization: number;
  requirement: number;
  code: string;
  title: string;
  description: string;
  state: "not_started" | "in_progress" | "compliant" | "not_applicable";
  note: string;
  updated_at: string;
}

export interface Subscription {
  id: number;
  organization: number;
  plan: string;
  status: string;
  current_period_start: string | null;
  current_period_end: string | null;
}

export interface Invoice {
  id: number;
  organization: number;
  number: string;
  amount: string;
  currency: string;
  status: string;
  issued_at: string;
  due_at: string | null;
}

export interface NotificationPreference {
  id: number;
  organization: number;
  channel: "email" | "telegram";
  destination: string;
  min_severity: number;
  notify_findings: boolean;
  notify_incidents: boolean;
  is_active: boolean;
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
