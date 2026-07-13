import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { useOrg } from "../../lib/org";
import { Card, Field, useList } from "../../lib/ui";
import type { Asset } from "../../lib/types";

const CRIT: Record<number, string> = { 1: "Низкая", 2: "Средняя", 3: "Высокая", 4: "Критическая" };

export default function Onboarding() {
  const qc = useQueryClient();
  const { current, currentId, setCurrentId } = useOrg();
  const [orgName, setOrgName] = useState("");
  const [bin, setBin] = useState("");

  const createOrg = useMutation({
    mutationFn: () => api.post("/organizations/", { name: orgName, bin }),
    onSuccess: async (res) => {
      await qc.invalidateQueries({ queryKey: ["organizations"] });
      setCurrentId(res.data.id);
      setOrgName("");
      setBin("");
    },
  });

  const assets = useList<Asset>("assets", "/assets/", currentId);
  const [kind, setKind] = useState("domain");
  const [value, setValue] = useState("");
  const [criticality, setCriticality] = useState(2);

  const addAsset = useMutation({
    mutationFn: () =>
      api.post("/assets/", { organization: currentId, kind, value, criticality }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["assets"] });
      setValue("");
    },
  });

  const [email, setEmail] = useState("");
  const [role, setRole] = useState("viewer");
  const invite = useMutation({
    mutationFn: () =>
      api.post("/memberships/", { organization: currentId, email, role }),
    onSuccess: () => setEmail(""),
  });

  return (
    <>
      <Card title="Организация">
        {current ? (
          <p className="muted">
            Текущая организация: <strong>{current.name}</strong>{" "}
            {current.bin && <>· БИН {current.bin}</>} · ваша роль: {current.my_role}
          </p>
        ) : (
          <p className="muted">У вас пока нет организации — создайте первую.</p>
        )}
        <div className="row" style={{ marginTop: 12 }}>
          <Field label="Название"><input value={orgName} onChange={(e) => setOrgName(e.target.value)} /></Field>
          <Field label="БИН/ИИН"><input value={bin} onChange={(e) => setBin(e.target.value)} /></Field>
          <button disabled={!orgName || createOrg.isPending} onClick={() => createOrg.mutate()}>
            Создать организацию
          </button>
        </div>
      </Card>

      {current && (
        <>
          <Card title="Периметр (активы)">
            <div className="row">
              <Field label="Тип">
                <select value={kind} onChange={(e) => setKind(e.target.value)}>
                  <option value="domain">Домен</option>
                  <option value="ip_range">IP-диапазон</option>
                  <option value="system">ИС</option>
                </select>
              </Field>
              <Field label="Значение"><input value={value} onChange={(e) => setValue(e.target.value)} placeholder="example.kz" /></Field>
              <Field label="Критичность">
                <select value={criticality} onChange={(e) => setCriticality(Number(e.target.value))}>
                  {Object.entries(CRIT).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                </select>
              </Field>
              <button disabled={!value || addAsset.isPending} onClick={() => addAsset.mutate()}>Добавить</button>
            </div>
            <div className="table-wrap" style={{ marginTop: 14 }}>
              <table>
                <thead><tr><th>Актив</th><th>Тип</th><th>Критичность</th></tr></thead>
                <tbody>
                  {(assets.data ?? []).map((a) => (
                    <tr key={a.id}><td>{a.value}</td><td>{a.kind}</td><td>{CRIT[a.criticality]}</td></tr>
                  ))}
                  {assets.data?.length === 0 && <tr><td colSpan={3} className="muted">Активов пока нет.</td></tr>}
                </tbody>
              </table>
            </div>
          </Card>

          <Card title="Пригласить коллегу">
            <p className="muted">Пользователь должен быть уже зарегистрирован (полноценный invite-flow — следующий шаг).</p>
            <div className="row" style={{ marginTop: 10 }}>
              <Field label="Email"><input value={email} onChange={(e) => setEmail(e.target.value)} /></Field>
              <Field label="Роль">
                <select value={role} onChange={(e) => setRole(e.target.value)}>
                  <option value="org_admin">Администратор</option>
                  <option value="security_manager">Security manager</option>
                  <option value="viewer">Наблюдатель</option>
                </select>
              </Field>
              <button disabled={!email || invite.isPending} onClick={() => invite.mutate()}>Пригласить</button>
            </div>
            {invite.isError && <div className="error">{(invite.error as any)?.response?.data?.email?.[0] ?? "Ошибка"}</div>}
            {invite.isSuccess && <div className="muted" style={{ color: "var(--ok)" }}>Добавлено.</div>}
          </Card>
        </>
      )}
    </>
  );
}
