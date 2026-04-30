import { LockKeyhole } from "lucide-react";
import { FormEvent, useState } from "react";
import { adminLogin } from "../lib/admin-api";

type Props = {
  onLoggedIn: () => void;
};

export function AdminLoginPage({ onLoggedIn }: Props) {
  const [email, setEmail] = useState("admin@example.com");
  const [password, setPassword] = useState("change-me");
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await adminLogin({ email, password });
      onLoggedIn();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to login.");
    }
  }

  return (
    <main className="admin-login">
      <form className="panel login-panel" onSubmit={submit}>
        <LockKeyhole aria-hidden="true" />
        <h1>Admin analytics</h1>
        <label>
          Email
          <input value={email} onChange={(event) => setEmail(event.target.value)} />
        </label>
        <label>
          Password
          <input type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
        </label>
        {error ? <p className="error">{error}</p> : null}
        <button className="primary-action" type="submit">
          Sign in
        </button>
      </form>
    </main>
  );
}

