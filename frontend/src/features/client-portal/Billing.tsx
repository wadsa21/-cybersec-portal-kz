import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { useOrg } from "../../lib/org";
import { Card, StatusBadge, useList } from "../../lib/ui";
import type { Invoice, Subscription } from "../../lib/types";

const PLANS = [
  ["soc_basic", "SOC базовый"],
  ["soc_extended", "SOC расширенный"],
];

export default function Billing() {
  const qc = useQueryClient();
  const { currentId } = useOrg();
  const subs = useList<Subscription>("subscriptions", "/subscriptions/", currentId);
  const invoices = useList<Invoice>("invoices", "/invoices/", currentId);
  const [plan, setPlan] = useState("soc_basic");

  const requestChange = useMutation({
    mutationFn: () =>
      api.post("/plan-change-requests/", { organization: currentId, requested_plan: plan }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["plan-change-requests"] }),
  });

  const sub = subs.data?.[0];

  return (
    <>
      <div className="grid cols-2">
        <Card title="Текущая подписка">
          {sub ? (
            <p>Тариф: <strong>{sub.plan}</strong> · статус: <StatusBadge value={sub.status} />
              {sub.current_period_end && <><br /><span className="muted">Период до {new Date(sub.current_period_end).toLocaleDateString()}</span></>}
            </p>
          ) : <p className="muted">Активной подписки нет.</p>}
          <div className="row" style={{ marginTop: 12 }}>
            <select value={plan} onChange={(e) => setPlan(e.target.value)}>
              {PLANS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
            <button disabled={requestChange.isPending} onClick={() => requestChange.mutate()}>Заявка на смену тарифа</button>
          </div>
          {requestChange.isSuccess && <p className="muted" style={{ color: "var(--ok)" }}>Заявка отправлена.</p>}
          <p className="muted" style={{ marginTop: 8 }}>Онлайн-оплата подключается отдельным шагом.</p>
        </Card>

        <Card title="Счета">
          <div className="table-wrap">
            <table>
              <thead><tr><th>№</th><th>Сумма</th><th>Статус</th><th>Дата</th></tr></thead>
              <tbody>
                {(invoices.data ?? []).map((i) => (
                  <tr key={i.id}>
                    <td>{i.number}</td>
                    <td>{i.amount} {i.currency}</td>
                    <td><StatusBadge value={i.status} /></td>
                    <td>{new Date(i.issued_at).toLocaleDateString()}</td>
                  </tr>
                ))}
                {invoices.data?.length === 0 && <tr><td colSpan={4} className="muted">Счетов пока нет.</td></tr>}
              </tbody>
            </table>
          </div>
        </Card>
      </div>
    </>
  );
}
