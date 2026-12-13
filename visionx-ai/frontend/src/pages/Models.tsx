import { useEffect, useState } from "react";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Cpu } from "lucide-react";
import { api, json } from "../services/api";
import { Badge, Card, Empty, ErrorBox } from "../components/ui";

type M = { id: number; name: string; version: string; kind: string; classes: string[]; metrics: any; is_active: boolean };
export default function Models({ admin }: { admin: boolean }) {
  const [ms, setMs] = useState<M[]>([]); const [jobs, setJobs] = useState<any[]>([]); const [err, setErr] = useState(""); const [ok, setOk] = useState("");
  const [name, setName] = useState(""); const [mf, setMf] = useState<File | null>(null); const [ds, setDs] = useState<File | null>(null); const [ep, setEp] = useState(10); const [bs, setBs] = useState(8); const [base, setBase] = useState("yolov8n.pt");
  const load = () => { json<M[]>("/api/models").then(setMs).catch((e) => setErr(e.message)); if (admin) json<any[]>("/api/training/jobs").then(setJobs).catch(() => {}); };
  useEffect(() => { load(); const t = setInterval(() => admin && json<any[]>("/api/training/jobs").then(setJobs).catch(() => {}), 5000); return () => clearInterval(t); }, []);
  async function post(path: string, fd: FormData, done: string) {
    setErr(""); setOk(""); const r = await api(path, { method: "POST", body: fd }); const j = await r.json().catch(() => ({}));
    if (!r.ok) return setErr(typeof j.detail === "string" ? j.detail : j.detail?.errors?.join(" · ") ?? "Request failed"); setOk(done); load();
  }
  return (
    <div className="space-y-4">
      {err && <ErrorBox msg={err} />}{ok && <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3 py-2 text-sm text-emerald-300">{ok}</div>}
      <Card title="Detection models">
        {ms.length === 0 ? <Empty icon={Cpu} text="No models registered yet." /> : <ul className="space-y-2">{ms.map((m) => <li key={m.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-white/5 px-3 py-2 text-sm">
          <div>{m.name} <span className="text-xs text-slate-500">{m.version} · {m.classes.length ? `${m.classes.length} classes` : "COCO classes"}{m.metrics?.map50 != null ? ` · mAP50 ${m.metrics.map50.toFixed(3)}` : ""}</span></div>
          <div className="flex items-center gap-2"><Badge tone={m.is_active ? "green" : "gray"}>{m.is_active ? "active" : m.kind}</Badge>
            {admin && !m.is_active && <><button className="btn-ghost !py-1" onClick={() => api(`/api/models/${m.id}/activate`, { method: "POST" }).then(load)}>Activate</button>
              {m.kind !== "pretrained" && <button className="btn-ghost !py-1" onClick={() => api(`/api/models/${m.id}`, { method: "DELETE" }).then(load)}>Delete</button>}</>}</div></li>)}</ul>}
        <p className="mt-2 text-[11px] text-slate-500">Model weights load on first inference. Active model applies server-wide.</p>
      </Card>
      {!admin ? <Card><p className="text-sm text-slate-400">Model upload and training are available to administrators only, because .pt weights can execute code when loaded.</p></Card> : <>
        <Card title="Upload custom weights (.pt / .onnx)">
          <div className="flex flex-wrap gap-2"><input className="input !w-48" placeholder="Model name" value={name} onChange={(e) => setName(e.target.value)} />
            <label className="btn-ghost cursor-pointer">{mf ? mf.name : "Choose file"}<input hidden type="file" accept=".pt,.onnx" onChange={(e) => setMf(e.target.files?.[0] ?? null)} /></label>
            <button className="btn-primary" disabled={!mf || !name} onClick={() => { const fd = new FormData(); fd.append("file", mf!); fd.append("name", name); post("/api/models/upload", fd, "Model validated and registered."); }}>Upload &amp; validate</button></div>
          <p className="mt-2 text-[11px] text-slate-500">Validated in an isolated process with a timeout. Only upload weights you trust.</p></Card>
        <Card title="Train on a custom dataset (YOLO format .zip with data.yaml)">
          <div className="flex flex-wrap items-end gap-2">
            <label className="btn-ghost cursor-pointer">{ds ? ds.name : "Choose dataset zip"}<input hidden type="file" accept=".zip" onChange={(e) => setDs(e.target.files?.[0] ?? null)} /></label>
            <label className="text-xs text-slate-400">Epochs<input className="input !w-20" type="number" min={1} max={300} value={ep} onChange={(e) => setEp(+e.target.value)} /></label>
            <label className="text-xs text-slate-400">Batch<input className="input !w-20" type="number" min={1} max={128} value={bs} onChange={(e) => setBs(+e.target.value)} /></label>
            <select className="input !w-32" value={base} onChange={(e) => setBase(e.target.value)}>{["yolov8n.pt", "yolov8s.pt", "yolov8m.pt", "yolo11n.pt", "yolo11s.pt"].map((b) => <option key={b}>{b}</option>)}</select>
            <button className="btn-primary" disabled={!ds} onClick={() => { const fd = new FormData(); fd.append("dataset", ds!); fd.append("epochs", String(ep)); fd.append("batch", String(bs)); fd.append("base_model", base); post("/api/training/jobs", fd, "Dataset validated. Training started in the background."); }}>Validate &amp; train</button></div></Card>
        <Card title="Training jobs">{jobs.length === 0 ? <Empty icon={Cpu} text="No training jobs yet." /> : jobs.map((j) => <div key={j.id} className="mb-4 rounded-xl bg-white/5 p-3 text-sm">
          <div className="flex justify-between"><span>Job #{j.id} · {j.dataset?.nc} classes · {j.params.epochs} epochs</span><Badge tone={j.status === "done" ? "green" : j.status === "failed" ? "red" : "amber"}>{j.status} {Math.round(j.progress * 100)}%</Badge></div>
          {j.error && <ErrorBox msg={j.error} />}
          {j.series.length > 0 && <div className="mt-2 h-44"><ResponsiveContainer><LineChart data={j.series}><CartesianGrid stroke="rgba(255,255,255,.06)" /><XAxis dataKey="epoch" stroke="#64748b" fontSize={11} /><YAxis stroke="#64748b" fontSize={11} /><Tooltip contentStyle={{ background: "#0a1128", border: "1px solid rgba(255,255,255,.1)" }} /><Line dataKey="box_loss" stroke="#f472b6" dot={false} /><Line dataKey="cls_loss" stroke="#fbbf24" dot={false} /><Line dataKey="map50" stroke="#34d399" dot={false} /></LineChart></ResponsiveContainer></div>}</div>)}</Card></>}
    </div>);
}
