import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { useOrg } from "../../lib/org";
import { Card, useList } from "../../lib/ui";
import type { ComplianceStatus } from "../../lib/types";

const STATES = [
  ["not_started", "Не начато"],
  ["in_progress", "В процессе"],
  ["compliant", "Соответствует"],
  ["not_applicable", "Не применимо"],
];

export default function Compliance() {
  const qc = useQueryClient();
  const { currentId } = useOrg();
  const { data } = useList<ComplianceStatus>("compliance", "/compliance/status/", currentId);
  const rows = data ?? [];

  const bootstrap = useMutation({
    mutationFn: () => api.post("/compliance/status/bootstrap/", { organization: currentId }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["compliance"] }),
  });

  const setState = useMutation({
    mutationFn: (v: { id: number; state: string }) =>
      api.patch(`/compliance/status/${v.id}/`, { state: v.state }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["compliance"] }),
  });

  async function exportPackage() {
    const res = await api.get("/compliance/status/export/", { params: { organization: currentId } });
    const blob = new Blob([JSON.stringify(res.data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `compliance-${currentId}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  const compliant = rows.filter((r) => r.state === "compliant").length;

  return (
    <>
      <div className="grid cols-3">
        <Card><div className="stat"><span className="num">{rows.length}</span><span className="lbl">Пунктов ЕТ РК</span></div></Card>
        <Card><div className="stat"><span className="num" style={{ color: "#16a34a" }}>{compliant}</span><span className="lbl">Соответствует</span></div></Card>
        <Card><div className="stat"><span className="num">{rows.length ? Math.round((compliant / rows.length) * 100) : 0}%</span><span className="lbl">Готовность</span></div></Card>
      </div>

      <Card
        title="Единые требования по ИБ (пост. РК №832)"
        actions={
          <div className="row">
            {rows.length === 0 && <button onClick={() => bootstrap.mutate()} disabled={bootstrap.isPending}>Инициализировать чек-лист</button>}
            {rows.length > 0 && <button className="ghost" onClick={exportPackage}>Экспорт пакета</button>}
          </div>
        }
      >
        <div className="table-wrap">
          <table>
            <thead><tr><th>Код</th><th>Требование</th><th>Статус</th></tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id}>
                  <td className="pill">{r.code}</td>
                  <td>{r.title}</td>
                  <td>
                    <select value={r.state} onChange={(e) => setState.mutate({ id: r.id, state: e.target.value })}>
                      {STATES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                    </select>
                  </td>
                </tr>
              ))}
              {rows.length === 0 && <tr><td colSpan={3} className="muted">Чек-лист не инициализирован.</td></tr>}
            </tbody>
          </table>
        </div>
      </Card>
    </>
  );
}
