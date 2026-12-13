import { useEffect, useState } from "react";
import { Cpu, Database, HardDrive, Users } from "lucide-react";
import { api, json } from "../services/api";
import { Badge, Card, ErrorBox, Metric } from "../components/ui";

const mb = (b: number) => (b / 1048576).toFixed(1) + " MB";
export default function Admin() {
  const [s, setS] = useState<any>(null); const [users, setUsers] = useState<any[]>([]); const [logs, setLogs] = useState<any[]>([]); const [days, setDays] = useState(0); const [msg, setMsg] = useState(""); const [err, setErr] = useState("");
  const load = () => Promise.all([json<any>("/api/admin/stats"), json<any[]>("/api/auth/users"), json<any[]>("/api/admin/logs?limit=30")]).then(([a, b, c]) => { setS(a); setUsers(b); setLogs(c); setDays(a.retention_days); }).catch((e) => setErr(e.message));
  useEffect(() => { load(); }, []);
  if (err) return <ErrorBox msg={err} />; if (!s) return <p className="text-slate-400">Loading…</p>;
  return (
    <div className="space-y-4">
      <Card><div className="text-sm text-slate-400">Founder</div><div className="text-lg font-semibold text-white">Ritesh Kumar Singh</div><div className="text-xs text-slate-400">Product: VisionX AI · Role: Founder &amp; Developer</div></Card>
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Metric icon={Users} label="Users" value={`${s.active_users}/${s.users}`} /><Metric icon={Database} label="Sessions (running)" value={`${s.sessions} (${s.running_sessions})`} />
        <Metric icon={HardDrive} label="Storage" value={mb(Object.values<number>(s.storage_bytes).reduce((a, b) => a + b, 0))} /><Metric icon={Cpu} label="Training running" value={s.training_jobs_running} /></div>
      <Card title="Users"><ul className="divide-y divide-white/5">{users.map((u) => <li key={u.id} className="flex items-center justify-between py-2 text-sm"><span>{u.email} <span className="text-xs text-slate-500">{u.role}</span></span>
        <div className="flex items-center gap-2"><Badge tone={u.is_active ? "green" : "red"}>{u.is_active ? "active" : "disabled"}</Badge>{u.role !== "admin" && <button className="btn-ghost !py-1" onClick={() => api(`/api/auth/users/${u.id}/active?active=${!u.is_active}`, { method: "PATCH" }).then(load)}>{u.is_active ? "Disable" : "Enable"}</button>}</div></li>)}</ul></Card>
      <Card title="Data retention (outputs & detection records)"><div className="flex flex-wrap items-center gap-2 text-sm"><input className="input !w-24" type="number" min={0} value={days} onChange={(e) => setDays(+e.target.value)} /> days (0 = keep forever)
        <button className="btn-ghost" onClick={() => api(`/api/admin/settings/retention?days=${days}`, { method: "PUT" }).then(() => setMsg("Saved."))}>Save</button>
        <button className="btn-ghost" onClick={async () => { const j = await json<any>("/api/admin/retention/run", { method: "POST" }); setMsg(`Deleted ${j.deleted_sessions} sessions.`); load(); }}>Run cleanup now</button><span className="text-xs text-slate-400">{msg}</span></div>
        <p className="mt-2 text-[11px] text-slate-500">Cleanup runs only when you press the button (no scheduler yet). Raw uploaded videos are deleted right after processing.</p></Card>
      <Card title="Audit log"><ul className="space-y-1 text-xs">{logs.map((l) => <li key={l.id} className="flex justify-between text-slate-300"><span>{l.action} <span className="text-slate-500">{l.detail}</span></span><span className="text-slate-500">{new Date(l.created_at).toLocaleString()}</span></li>)}</ul></Card>
    </div>);
}
