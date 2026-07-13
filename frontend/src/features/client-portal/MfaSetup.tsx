import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { Card } from "../../lib/ui";

export default function MfaSetup() {
  const { refreshMfa } = useAuth();
  const navigate = useNavigate();
  const [otpauth, setOtpauth] = useState("");
  const [token, setToken] = useState("");
  const [error, setError] = useState("");

  async function provision() {
    const { data } = await api.post("/auth/mfa/provision/");
    setOtpauth(data.otpauth_url);
  }

  async function confirm() {
    setError("");
    try {
      await api.post("/auth/mfa/confirm/", { otp_token: token });
      await refreshMfa();
      navigate("/findings");
    } catch (e: any) {
      setError(e.response?.data?.otp_token || e.response?.data?.detail || "Неверный код.");
    }
  }

  // Extract the shared secret for manual entry from the otpauth URI.
  const secret = otpauth ? new URLSearchParams(otpauth.split("?")[1]).get("secret") : null;

  return (
    <Card title="Двухфакторная аутентификация (TOTP)">
      <p className="muted">
        Данные о найденных уязвимостях — чувствительные, поэтому вход в портал защищён обязательным вторым фактором.
      </p>
      {!otpauth ? (
        <button onClick={provision} style={{ marginTop: 10 }}>Начать настройку</button>
      ) : (
        <>
          <p style={{ marginTop: 12 }}>
            Добавьте аккаунт в приложение-аутентификатор (Google Authenticator, Aegis и т.п.).
          </p>
          <p className="muted">Секретный ключ для ручного ввода:</p>
          <code style={{ display: "block", padding: 10, background: "#f1f5f9", borderRadius: 8, wordBreak: "break-all" }}>{secret}</code>
          <p className="muted" style={{ fontSize: "0.78rem", marginTop: 6 }}>otpauth URI: {otpauth}</p>
          <div className="row" style={{ marginTop: 14 }}>
            <input value={token} onChange={(e) => setToken(e.target.value)} placeholder="6-значный код" inputMode="numeric" />
            <button onClick={confirm} disabled={!token}>Подтвердить и включить</button>
          </div>
          {error && <div className="error">{error}</div>}
        </>
      )}
    </Card>
  );
}
