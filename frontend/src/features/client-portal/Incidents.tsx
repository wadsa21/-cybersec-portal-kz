import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { useOrg } from "../../lib/org";
import { Card, SeverityBadge, useList } from "../../lib/ui";
import type { Incident } from "../../lib/types";

const STATUS = [
  ["new", "Новый"],
  ["acknowledged", "Принят"],
  ["resolved", "Решён"],
  ["false_positive", "Ложное"],
];

export default function Incidents() {
  const qc = useQueryClient();
  const { currentId } = useOrg();
  const { data } = useList<Incident>("incidents", "/incidents/", currentId);

  const trend = useQuery({
    queryKey: ["incident-trend", currentId],
    enabled: currentId != null,
    queryFn: async () => {
      const res = await api.get("/incidents/trend/", { params: { organization: currentId } });
      return res.data as { day: string; severity: number; count: number }[];
    },
  });

  const setStatus = useMutation({
    mutationFn: (v: { id: number; status: string }) =>
      api.patch(`/incidents/${v.id}/`, { status: v.status }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["incidents"] }),
  });

  const incidents = data ?? [];
  const breached = incidents.filter((i) => i.sla_breached).length;

  // Aggregate trend counts per day for a simple bar viz.
  const byDay = new Map<string, number>();
  (trend.data ?? []).forEach((r) => byDay.set(r.day, (byDay.get(r.day) ?? 0) + r.count));
  const days = [...byDay.entries()].sort();
  const max = Math.max(1, ...days.map(([, c]) => c));

  return (
    <>
      <div className="grid cols-3">
        <Card><div className="stat"><span className="num">{incidents.length}</span><span className="lbl">Всего событий</span></div></Card>
        <Card><div className="stat"><span className="num" style={{ color: "#dc2626" }}>{incidents.filter((i) => i.severity >= 3).length}</span><span className="lbl">Высокой критичности</span></div></Card>
        <Card><div className="stat"><span className="num" style={{ color: breached ? "#dc2626" : "#16a34a" }}>{breached}</span><span className="lbl">Нарушен SLA</span></div></Card>
      </div>

      <Card title="Тренд событий">
        {days.length === 0 ? (
          <p className="muted">Данных пока нет.</p>
        ) : (
          <div style={{ display: "flex", gap: 6, alignItems: "flex-end", height: 120 }}>
            {days.map(([day, c]) => (
              <div key={day} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
                <div title={`${c}`} style={{ width: 26, height: `${(c / max) * 100}px`, background: "var(--brand-2)", borderRadius: 4 }} />
                <span className="muted" style={{ fontSize: "0.65rem" }}>{day.slice(5)}</span>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card title="Лента инцидентов мониторинга">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Событие</th><th>Актив</th><th>Источник</th><th>Критичность</th><th>SLA</th><th>Статус</th></tr></thead>
            <tbody>
              {incidents.map((i) => (
                <tr key={i.id}>
                  <td>{i.title}</td>
                  <td>{i.asset_value ?? "—"}</td>
                  <td>{i.source}</td>
                  <td><SeverityBadge level={i.severity} label={i.severity_label} /></td>
                  <td className={i.sla_breached ? "sla-breach" : ""}>{i.sla_due_at ? new Date(i.sla_due_at).toLocaleString() : "—"}{i.sla_breached && " ⚠"}</td>
                  <td>
                    <select value={i.status} onChange={(e) => setStatus.mutate({ id: i.id, status: e.target.value })}>
                      {STATUS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                    </select>
                  </td>
                </tr>
              ))}
              {incidents.length === 0 && <tr><td colSpan={6} className="muted">Инцидентов пока нет.</td></tr>}
            </tbody>
          </table>
        </div>
      </Card>
    </>
  );
}
