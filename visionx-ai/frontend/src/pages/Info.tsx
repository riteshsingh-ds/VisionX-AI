import { useEffect, useState } from "react";
import { Trash2 } from "lucide-react";
import { api, json } from "../services/api";
import { Card, Empty, ErrorBox } from "../components/ui";

export function Settings() {
  const [rules, setRules] = useState<any[]>([]); const [label, setLabel] = useState("person"); const [n, setN] = useState(5); const [sev, setSev] = useState("medium"); const [err, setErr] = useState("");
  const load = () => json<any[]>("/api/rules").then(setRules).catch((e) => setErr(e.message)); useEffect(() => { load(); }, []);
  return (
    <div className="space-y-4">
      <Card title="Alert rules (count thresholds)">
        <div className="flex flex-wrap items-center gap-2 text-sm"><input className="input !w-36" value={label} onChange={(e) => setLabel(e.target.value)} placeholder="class or *" /> count ≥ <input className="input !w-20" type="number" min={1} value={n} onChange={(e) => setN(+e.target.value)} />
          <select className="input !w-28" value={sev} onChange={(e) => setSev(e.target.value)}><option>low</option><option>medium</option><option>high</option></select>
          <button className="btn-primary" onClick={async () => { const r = await api("/api/rules", { method: "POST", body: JSON.stringify({ label, min_count: n, severity: sev }) }); if (!r.ok) setErr("Invalid rule"); load(); }}>Add rule</button></div>
        {err && <div className="mt-2"><ErrorBox msg={err} /></div>}
        <div className="mt-3">{rules.length === 0 ? <Empty icon={Trash2} text="No alert rules yet." /> : <ul className="space-y-1 text-sm">{rules.map((r) => <li key={r.id} className="flex justify-between rounded-lg bg-white/5 px-3 py-1.5"><span>{r.label} ≥ {r.min_count} · {r.severity}</span><button onClick={() => api(`/api/rules/${r.id}`, { method: "DELETE" }).then(load)}><Trash2 size={14} /></button></li>)}</ul>}</div>
        <p className="mt-2 text-[11px] text-slate-500">Each rule fires once per detection session (checked per frame). Email notifications are not implemented.</p></Card>
      <Card title="Privacy & data handling"><ul className="list-disc space-y-1 pl-5 text-sm text-slate-300"><li>Only process cameras you are authorized to monitor.</li><li>No facial recognition or identity inference.</li><li>Live frames are processed and discarded; videos are not recorded.</li><li>Uploaded videos are deleted after processing; annotated outputs stay until your admin's retention cleanup.</li><li>Camera credentials are encrypted at rest and never returned by the API.</li></ul></Card>
    </div>);
}
export function About() {
  return (
    <Card title="About VisionX AI"><div className="space-y-3 text-sm text-slate-300">
      <p className="text-lg font-semibold text-white">See More. Detect Smarter. Understand Everything.</p>
      <p>VisionX AI is a computer-vision platform for object detection, multi-object tracking, counting and zone monitoring, built on YOLO (Ultralytics), OpenCV, FastAPI and React.</p>
      <div className="rounded-xl bg-white/5 p-4"><div className="text-xs text-slate-400">Founder</div><div className="text-lg font-semibold text-white">Ritesh Kumar Singh</div><div className="text-xs text-slate-400">Founded &amp; Developed by Ritesh Kumar Singh</div></div>
      <p className="text-xs text-slate-500">Accuracy and speed depend on the model and your hardware; no figures are claimed without your own benchmarking.</p></div></Card>);
}
