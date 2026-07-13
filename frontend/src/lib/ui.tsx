import type { ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "./api";
import { unwrap } from "./org";

export function Card({ title, children, actions }: { title?: string; children: ReactNode; actions?: ReactNode }) {
  return (
    <section className="card">
      {(title || actions) && (
        <header className="card-head">
          {title && <h2>{title}</h2>}
          {actions}
        </header>
      )}
      {children}
    </section>
  );
}

const SEVERITY_COLORS: Record<number, string> = {
  0: "#6b7280",
  1: "#2563eb",
  2: "#d97706",
  3: "#ea580c",
  4: "#dc2626",
};

export function SeverityBadge({ level, label }: { level: number; label: string }) {
  return (
    <span className="badge" style={{ background: SEVERITY_COLORS[level] ?? "#6b7280" }}>
      {label}
    </span>
  );
}

export function StatusBadge({ value }: { value: string }) {
  return <span className="badge badge-status">{value.replace(/_/g, " ")}</span>;
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

/** Fetch a list endpoint, filtered by organization, unwrapping pagination. */
export function useList<T>(key: string, path: string, orgId: number | null, params: Record<string, unknown> = {}) {
  return useQuery({
    queryKey: [key, orgId, params],
    enabled: orgId != null,
    queryFn: async () => {
      const res = await api.get(path, { params: { organization: orgId, ...params } });
      return unwrap<T>(res.data);
    },
  });
}
