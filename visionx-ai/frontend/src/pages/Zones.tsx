import { useEffect, useState } from "react";
import { MapPin, Trash2 } from "lucide-react";
import { api, json } from "../services/api";
import { Badge, Card, Empty, ErrorBox, sevTone } from "../components/ui";

type Zone = { id: number; name: string; polygon: number[][]; classes: string[]; severity: string };
export default function Zones() {
  const [zones, setZones] = useState<Zone[]>([]); const [bg, setBg] = useState(""); const [pts, setPts] = useState<number[][]>([]);
  const [name, setName] = useState(""); const [classes, setClasses] = useState(""); const [sev, setSev] = useState("high"); const [err, setErr] = useState("");
  const load = () => json<Zone[]>("/api/zones").then(setZones).catch((e) => setErr(e.message)); useEffect(() => { load(); }, []);
  async function save() {
    setErr(""); const r = await api("/api/zones", { method: "POST", body: JSON.stringify({ name, polygon: pts, classes: classes.split(",").map((s) => s.trim()).filter(Boolean), severity: sev }) });
    if (!r.ok) return setErr("Could not save zone (need a name and at least 3 points)."); setPts([]); setName(""); load();
  }
  const poly = (p: number[][]) => p.map(([x, y]) => `${x * 100},${y * 100}`).join(" ");
  return (
    <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
      <Card title="Draw a restricted zone">
        <p className="mb-2 text-xs text-slate-400">Choose a reference frame from your camera, then click to place polygon points. Zones are stored relative to the frame, so they apply at any resolution.</p>
        <label className="btn-ghost mb-3 cursor-pointer">Choose reference image<input hidden type="file" accept="image/*" onChange={(e) => { const f = e.target.files?.[0]; if (f) { setBg(URL.createObjectURL(f)); setPts([]); } }} /></label>
        {!bg ? <Empty icon={MapPin} text="Upload a reference frame to start drawing a zone." /> :
          <div className="relative cursor-crosshair overflow-hidden rounded-xl" onClick={(e) => { const r = e.currentTarget.getBoundingClientRect(); setPts([...pts, [Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)), Math.min(1, Math.max(0, (e.clientY - r.top) / r.height))]]); }}>
            <img src={bg} className="w-full select-none" draggable={false} />
            <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="absolute inset-0 h-full w-full">
              {zones.map((z) => <polygon key={z.id} points={poly(z.polygon)} fill="rgba(239,68,68,.2)" stroke="#ef4444" strokeWidth=".4" />)}
              {pts.length > 0 && <polygon points={poly(pts)} fill="rgba(79,140,255,.25)" stroke="#4f8cff" strokeWidth=".4" />}
            </svg></div>}
        <div className="mt-3 flex flex-wrap gap-2">
          <input className="input !w-40" placeholder="Zone name" value={name} onChange={(e) => setName(e.target.value)} />
          <input className="input !w-44" placeholder="Classes (blank = all)" value={classes} onChange={(e) => setClasses(e.target.value)} />
          <select className="input !w-28" value={sev} onChange={(e) => setSev(e.target.value)}><option>high</option><option>medium</option><option>low</option></select>
          <button className="btn-ghost" onClick={() => setPts(pts.slice(0, -1))} disabled={!pts.length}>Undo point</button>
          <button className="btn-primary" onClick={save} disabled={pts.length < 3 || !name}>Save zone</button>
        </div>
        {err && <div className="mt-3"><ErrorBox msg={err} /></div>}
      </Card>
      <Card title="Your zones">
        {zones.length === 0 ? <Empty icon={MapPin} text="No restricted zones yet. Draw one to start intrusion monitoring." /> :
          <ul className="space-y-2">{zones.map((z) => <li key={z.id} className="flex items-center justify-between rounded-xl bg-white/5 px-3 py-2 text-sm">
            <div>{z.name}<div className="text-xs text-slate-500">{z.classes.length ? z.classes.join(", ") : "all classes"}</div></div>
            <div className="flex items-center gap-2"><Badge tone={sevTone(z.severity)}>{z.severity}</Badge><button onClick={async () => { await api(`/api/zones/${z.id}`, { method: "DELETE" }); load(); }}><Trash2 size={15} /></button></div></li>)}</ul>}
        <p className="mt-3 text-[11px] text-slate-500">Zones are applied automatically to image, video and live detection.</p>
      </Card>
    </div>);
}
