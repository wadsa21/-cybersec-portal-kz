import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { useOrg } from "../../lib/org";
import { Card, StatusBadge, useList } from "../../lib/ui";
import type { Asset, CatalogItem, ServiceOrder } from "../../lib/types";
import { unwrap } from "../../lib/org";

export default function Catalog() {
  const qc = useQueryClient();
  const { currentId } = useOrg();
  const [selectedItem, setSelectedItem] = useState<number | null>(null);
  const [scope, setScope] = useState<number[]>([]);
  const [note, setNote] = useState("");

  const catalog = useQuery({
    queryKey: ["catalog"],
    queryFn: async () => unwrap<CatalogItem>((await api.get("/catalog/")).data),
  });
  const assets = useList<Asset>("assets", "/assets/", currentId);
  const orders = useList<ServiceOrder>("orders", "/orders/", currentId);

  const order = useMutation({
    mutationFn: () =>
      api.post("/orders/", { organization: currentId, catalog_item: selectedItem, scope, note }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["orders"] });
      setSelectedItem(null);
      setScope([]);
      setNote("");
    },
  });

  return (
    <>
      <Card title="Каталог услуг">
        <div className="grid cols-2">
          {(catalog.data ?? []).map((c) => (
            <div key={c.id} className="card" style={{ boxShadow: "none", border: selectedItem === c.id ? "2px solid var(--brand-2)" : undefined }}>
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <strong>{c.name}</strong>
                <span className="pill">{c.kind}{c.level !== "none" && `/${c.level}`}</span>
              </div>
              <p className="muted">{c.description}</p>
              <button className="small" onClick={() => setSelectedItem(c.id)}>Заказать</button>
            </div>
          ))}
        </div>
      </Card>

      {selectedItem && (
        <Card title="Оформление заявки" actions={<button className="ghost small" onClick={() => setSelectedItem(null)}>Отмена</button>}>
          <p className="muted">Выберите активы (периметр) для услуги:</p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 10, margin: "10px 0" }}>
            {(assets.data ?? []).map((a) => (
              <label key={a.id} style={{ display: "flex", gap: 6, alignItems: "center" }}>
                <input
                  type="checkbox"
                  checked={scope.includes(a.id)}
                  onChange={(e) =>
                    setScope(e.target.checked ? [...scope, a.id] : scope.filter((x) => x !== a.id))
                  }
                />
                {a.value}
              </label>
            ))}
            {assets.data?.length === 0 && <span className="muted">Сначала добавьте активы в разделе «Организация».</span>}
          </div>
          <textarea placeholder="Комментарий / желаемое окно проведения" value={note} onChange={(e) => setNote(e.target.value)} style={{ width: "100%" }} rows={3} />
          <button style={{ marginTop: 10 }} disabled={order.isPending} onClick={() => order.mutate()}>Подать заявку</button>
        </Card>
      )}

      <Card title="Мои заявки">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Услуга</th><th>Активов</th><th>Статус</th><th>Создана</th></tr></thead>
            <tbody>
              {(orders.data ?? []).map((o) => (
                <tr key={o.id}>
                  <td>{o.catalog_item_name}</td>
                  <td>{o.scope.length}</td>
                  <td><StatusBadge value={o.status} /></td>
                  <td>{new Date(o.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
              {orders.data?.length === 0 && <tr><td colSpan={4} className="muted">Заявок пока нет.</td></tr>}
            </tbody>
          </table>
        </div>
      </Card>
    </>
  );
}
