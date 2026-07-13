import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { useOrg } from "../../lib/org";
import { Card, SeverityBadge, StatusBadge, useList } from "../../lib/ui";
import type { Finding } from "../../lib/types";

const CLIENT_STATUS = [
  ["open", "Открыто"],
  ["in_progress", "В работе"],
  ["remediated_pending_retest", "Устранено, нужен ретест"],
  ["risk_accepted", "Риск принят"],
];

export default function Findings() {
  const qc = useQueryClient();
  const { currentId } = useOrg();
  const { data } = useList<Finding>("findings", "/findings/", currentId);
  const [openId, setOpenId] = useState<number | null>(null);
  const [comment, setComment] = useState("");

  const findings = data ?? [];
  const open = findings.find((f) => f.id === openId) ?? null;
  const bySeverity = (n: number) => findings.filter((f) => f.severity === n).length;

  const setStatus = useMutation({
    mutationFn: (v: { id: number; client_status: string }) =>
      api.patch(`/findings/${v.id}/`, { client_status: v.client_status }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["findings"] }),
  });

  const addComment = useMutation({
    mutationFn: (id: number) => api.post(`/findings/${id}/comments/`, { body: comment }),
    onSuccess: () => {
      setComment("");
      qc.invalidateQueries({ queryKey: ["findings"] });
      qc.invalidateQueries({ queryKey: ["finding-detail"] });
    },
  });

  return (
    <>
      <div className="grid cols-4">
        <Card><div className="stat"><span className="num">{findings.length}</span><span className="lbl">Всего находок</span></div></Card>
        <Card><div className="stat"><span className="num" style={{ color: "#dc2626" }}>{bySeverity(4)}</span><span className="lbl">Критических</span></div></Card>
        <Card><div className="stat"><span className="num" style={{ color: "#ea580c" }}>{bySeverity(3)}</span><span className="lbl">Высоких</span></div></Card>
        <Card><div className="stat"><span className="num" style={{ color: "#16a34a" }}>{findings.filter((f) => f.client_status === "risk_accepted" || f.status === "resolved").length}</span><span className="lbl">Закрыто/принято</span></div></Card>
      </div>

      <Card title="Находки и уязвимости">
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Название</th><th>Актив</th><th>Критичность</th><th>CVSS</th><th>Статус</th><th>Мой статус</th><th></th></tr>
            </thead>
            <tbody>
              {findings.map((f) => (
                <tr key={f.id}>
                  <td>{f.title}{f.cve_id && <span className="pill" style={{ marginLeft: 6 }}>{f.cve_id}</span>}</td>
                  <td>{f.asset_value}</td>
                  <td><SeverityBadge level={f.severity} label={f.severity_label} /></td>
                  <td>{f.cvss_score ?? "—"}</td>
                  <td><StatusBadge value={f.status} /></td>
                  <td>
                    <select value={f.client_status} onChange={(e) => setStatus.mutate({ id: f.id, client_status: e.target.value })}>
                      {CLIENT_STATUS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                    </select>
                  </td>
                  <td><button className="ghost small" onClick={() => setOpenId(f.id)}>Детали</button></td>
                </tr>
              ))}
              {findings.length === 0 && <tr><td colSpan={7} className="muted">Находок пока нет.</td></tr>}
            </tbody>
          </table>
        </div>
      </Card>

      {open && (
        <Card title={open.title} actions={<button className="ghost small" onClick={() => setOpenId(null)}>Закрыть</button>}>
          <p className="muted">Актив: {open.asset_value} · Критичность: {open.severity_label} · Статус: {open.status}</p>
          {open.description && <p><strong>Описание.</strong> {open.description}</p>}
          {open.remediation && <p><strong>Рекомендации.</strong> {open.remediation}</p>}
          {open.evidence.length > 0 && (
            <>
              <h3 style={{ fontSize: "0.95rem", marginTop: 10 }}>Доказательства</h3>
              <ul>{open.evidence.map((e) => <li key={e.id}>{e.label}{e.file && <> — <a href={e.file} style={{ color: "var(--brand-2)" }}>файл</a></>}</li>)}</ul>
            </>
          )}
          <h3 style={{ fontSize: "0.95rem", marginTop: 10 }}>Обсуждение с аналитиком</h3>
          {open.comments.map((c) => (
            <p key={c.id} style={{ margin: "6px 0" }}><strong>{c.author_name || "—"}:</strong> {c.body} <span className="muted">{new Date(c.created_at).toLocaleString()}</span></p>
          ))}
          <div className="row" style={{ marginTop: 8 }}>
            <input style={{ flex: 1 }} value={comment} onChange={(e) => setComment(e.target.value)} placeholder="Задать вопрос аналитику…" />
            <button disabled={!comment || addComment.isPending} onClick={() => addComment.mutate(open.id)}>Отправить</button>
          </div>
        </Card>
      )}
    </>
  );
}
