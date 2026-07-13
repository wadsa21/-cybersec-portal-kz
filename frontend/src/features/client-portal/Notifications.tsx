import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { useOrg } from "../../lib/org";
import { Card, Field, useList } from "../../lib/ui";
import type { NotificationPreference } from "../../lib/types";

const SEV = [
  [1, "Low"],
  [2, "Medium"],
  [3, "High"],
  [4, "Critical"],
] as const;

export default function NotificationsSettings() {
  const qc = useQueryClient();
  const { currentId } = useOrg();
  const { data } = useList<NotificationPreference>("notification-preferences", "/notification-preferences/", currentId);

  const [channel, setChannel] = useState("email");
  const [destination, setDestination] = useState("");
  const [minSeverity, setMinSeverity] = useState(3);

  const create = useMutation({
    mutationFn: () =>
      api.post("/notification-preferences/", {
        organization: currentId,
        channel,
        destination,
        min_severity: minSeverity,
        notify_findings: true,
        notify_incidents: true,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["notification-preferences"] });
      setDestination("");
    },
  });

  const remove = useMutation({
    mutationFn: (id: number) => api.delete(`/notification-preferences/${id}/`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notification-preferences"] }),
  });

  return (
    <Card title="Уведомления">
      <p className="muted">Настройте, кого и при какой критичности оповещать о новых находках и инцидентах.</p>
      <div className="row" style={{ marginTop: 12 }}>
        <Field label="Канал">
          <select value={channel} onChange={(e) => setChannel(e.target.value)}>
            <option value="email">Email</option>
            <option value="telegram">Telegram</option>
          </select>
        </Field>
        <Field label="Получатель"><input value={destination} onChange={(e) => setDestination(e.target.value)} placeholder="soc@company.kz" /></Field>
        <Field label="Порог критичности">
          <select value={minSeverity} onChange={(e) => setMinSeverity(Number(e.target.value))}>
            {SEV.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
        </Field>
        <button disabled={!destination || create.isPending} onClick={() => create.mutate()}>Добавить</button>
      </div>

      <div className="table-wrap" style={{ marginTop: 16 }}>
        <table>
          <thead><tr><th>Канал</th><th>Получатель</th><th>Порог</th><th></th></tr></thead>
          <tbody>
            {(data ?? []).map((p) => (
              <tr key={p.id}>
                <td>{p.channel}</td>
                <td>{p.destination}</td>
                <td>{SEV.find(([v]) => v === p.min_severity)?.[1] ?? p.min_severity}</td>
                <td><button className="ghost small" onClick={() => remove.mutate(p.id)}>Удалить</button></td>
              </tr>
            ))}
            {data?.length === 0 && <tr><td colSpan={4} className="muted">Получателей пока нет.</td></tr>}
          </tbody>
        </table>
      </div>
    </Card>
  );
}
