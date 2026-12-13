import { useState } from "react";
import { Eye } from "lucide-react";
import { setTokens } from "../services/api";
import { ErrorBox } from "../components/ui";

export default function Login({ onDone }: { onDone: () => void }) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState(""); const [password, setPassword] = useState(""); const [name, setName] = useState("");
  const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  async function submit(e: React.FormEvent) {
    e.preventDefault(); setErr(""); setBusy(true);
    try {
      const post = (p: string, b: object) => fetch(p, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b) });
      if (mode === "register") { const r = await post("/api/auth/register", { email, password, full_name: name }); if (!r.ok) { const j = await r.json().catch(() => ({})); throw new Error(typeof j.detail === "string" ? j.detail : "Registration failed. Check email and password (min 8 characters)."); } }
      const r = await post("/api/auth/login", { email, password });
      if (!r.ok) throw new Error("Invalid email or password");
      setTokens(await r.json()); onDone();
    } catch (x: any) { setErr(typeof x.message === "string" ? x.message : "Something went wrong. Is the backend running?"); } finally { setBusy(false); }
  }
  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <form onSubmit={submit} className="glass w-full max-w-sm space-y-4 p-6">
        <div className="text-center">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-neon to-violet"><Eye className="text-white" /></div>
          <h1 className="text-2xl font-bold text-white">VisionX AI</h1>
          <p className="text-xs text-slate-400">See More. Detect Smarter. Understand Everything.</p>
        </div>
        {mode === "register" && <input className="input" placeholder="Full name" value={name} onChange={(e) => setName(e.target.value)} />}
        <input className="input" type="email" required placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input className="input" type="password" required minLength={8} placeholder="Password (min 8 characters)" value={password} onChange={(e) => setPassword(e.target.value)} />
        {err && <ErrorBox msg={err} />}
        <button className="btn-primary w-full" disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}</button>
        <button type="button" className="w-full text-xs text-slate-400 hover:text-white" onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "No account? Register" : "Have an account? Sign in"}</button>
        <p className="text-center text-[11px] text-slate-500">Founded &amp; Developed by Ritesh Kumar Singh</p>
      </form>
    </div>);
}
