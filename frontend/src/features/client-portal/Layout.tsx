import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../../lib/auth";
import { useOrg } from "../../lib/org";

const NAV = [
  { to: "/findings", label: "Находки" },
  { to: "/incidents", label: "Мониторинг" },
  { to: "/compliance", label: "Комплаенс" },
  { to: "/catalog", label: "Услуги" },
  { to: "/billing", label: "Биллинг" },
  { to: "/notifications", label: "Уведомления" },
  { to: "/onboarding", label: "Организация" },
];

export default function Layout() {
  const { logout, mfaEnabled } = useAuth();
  const { orgs, currentId, setCurrentId, current } = useOrg();

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="logo">
          Портал ИБ
          <small>self-service кабинет</small>
        </div>
        {NAV.map((n) => (
          <NavLink key={n.to} to={n.to} className="nav-link">
            {n.label}
          </NavLink>
        ))}
        <div className="spacer" />
        {!mfaEnabled && (
          <NavLink to="/mfa" className="nav-link" style={{ color: "#fca5a5" }}>
            ⚠ Включить 2FA
          </NavLink>
        )}
        <a className="nav-link" href="#" onClick={(e) => { e.preventDefault(); logout(); }}>
          Выйти
        </a>
      </aside>

      <div className="main">
        <div className="topbar">
          <strong>{current ? current.name : "Нет организации"}</strong>
          <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
            <span className="pill">{mfaEnabled ? "2FA включена" : "2FA выключена"}</span>
            {orgs.length > 0 && (
              <select value={currentId ?? ""} onChange={(e) => setCurrentId(Number(e.target.value))}>
                {orgs.map((o) => (
                  <option key={o.id} value={o.id}>{o.name}</option>
                ))}
              </select>
            )}
          </div>
        </div>
        <div className="content">
          <Outlet />
        </div>
      </div>
    </div>
  );
}
