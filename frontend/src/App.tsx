import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./lib/auth";
import { OrgProvider } from "./lib/org";
import Login from "./features/client-portal/Login";
import Layout from "./features/client-portal/Layout";
import Onboarding from "./features/client-portal/Onboarding";
import Catalog from "./features/client-portal/Catalog";
import Findings from "./features/client-portal/Findings";
import Incidents from "./features/client-portal/Incidents";
import Compliance from "./features/client-portal/Compliance";
import Billing from "./features/client-portal/Billing";
import NotificationsSettings from "./features/client-portal/Notifications";
import MfaSetup from "./features/client-portal/MfaSetup";

export default function App() {
  const { authed } = useAuth();

  if (!authed) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    );
  }

  return (
    <OrgProvider>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Navigate to="/findings" replace />} />
          <Route path="onboarding" element={<Onboarding />} />
          <Route path="catalog" element={<Catalog />} />
          <Route path="findings" element={<Findings />} />
          <Route path="incidents" element={<Incidents />} />
          <Route path="compliance" element={<Compliance />} />
          <Route path="billing" element={<Billing />} />
          <Route path="notifications" element={<NotificationsSettings />} />
          <Route path="mfa" element={<MfaSetup />} />
          <Route path="*" element={<Navigate to="/findings" replace />} />
        </Route>
      </Routes>
    </OrgProvider>
  );
}
