import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../lib/auth";
import { api } from "../../lib/api";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [otp, setOtp] = useState("");
  const [needOtp, setNeedOtp] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "register") {
        await api.post("/auth/register/", { username, email, password });
        await login(username, password);
      } else {
        await login(username, password, otp);
      }
      navigate("/findings");
    } catch (err: any) {
      const data = err.response?.data;
      if (data?.otp_token) {
        setNeedOtp(true);
        setError("Введите код двухфакторной аутентификации.");
      } else {
        setError(data?.detail || data?.username?.[0] || "Ошибка входа.");
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-wrap">
      <form className="login-card" onSubmit={submit}>
        <h1>Портал ИБ</h1>
        <p className="sub">Кабинет клиента · кибербезопасность как услуга</p>

        <label className="field">
          <span>Логин</span>
          <input value={username} onChange={(e) => setUsername(e.target.value)} required />
        </label>
        {mode === "register" && (
          <label className="field">
            <span>Email</span>
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </label>
        )}
        <label className="field">
          <span>Пароль</span>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        {mode === "login" && needOtp && (
          <label className="field">
            <span>Код 2FA</span>
            <input value={otp} onChange={(e) => setOtp(e.target.value)} inputMode="numeric" />
          </label>
        )}

        {error && <div className="error">{error}</div>}

        <button type="submit" disabled={busy} style={{ width: "100%", marginTop: 6 }}>
          {mode === "login" ? "Войти" : "Зарегистрироваться"}
        </button>

        <p className="muted" style={{ marginTop: 16, textAlign: "center" }}>
          {mode === "login" ? "Нет аккаунта?" : "Уже есть аккаунт?"}{" "}
          <a
            href="#"
            onClick={(e) => {
              e.preventDefault();
              setMode(mode === "login" ? "register" : "login");
              setError("");
            }}
            style={{ color: "var(--brand-2)" }}
          >
            {mode === "login" ? "Регистрация" : "Вход"}
          </a>
        </p>
      </form>
    </div>
  );
}
