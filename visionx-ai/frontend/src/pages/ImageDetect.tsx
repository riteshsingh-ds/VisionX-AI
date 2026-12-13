import { useState } from "react";
import { Download, ImageUp } from "lucide-react";
import { api, blobUrl, download, Det } from "../services/api";
import { Card, Empty, ErrorBox, Spinner } from "../components/ui";

export default function ImageDetect() {
  const [file, setFile] = useState<File | null>(null); const [orig, setOrig] = useState(""); const [out, setOut] = useState("");
  const [conf, setConf] = useState(0.4); const [classes, setClasses] = useState("");
  const [res, setRes] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  async function run() {
    if (!file) return; setBusy(true); setErr(""); setRes(null); setOut("");
    try {
      const fd = new FormData(); fd.append("file", file); fd.append("conf", String(conf)); if (classes.trim()) fd.append("classes", classes);
      const r = await api("/api/detect/image", { method: "POST", body: fd });
      const j = await r.json(); if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : "Detection failed");
      setRes(j); setOut(await blobUrl(j.annotated_url));
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }
  return (
    <div className="space-y-4">
      <Card title="Image detection">
        <div className="flex flex-wrap items-end gap-3">
          <label className="btn-ghost cursor-pointer"><ImageUp size={16} />{file ? file.name : "Choose image"}
            <input hidden type="file" accept=".jpg,.jpeg,.png,.bmp,.webp" onChange={(e) => { const f = e.target.files?.[0] ?? null; setFile(f); setRes(null); setOut(""); setOrig(f ? URL.createObjectURL(f) : ""); }} /></label>
          <label className="text-xs text-slate-400">Confidence {Math.round(conf * 100)}%
            <input type="range" min={0.05} max={0.95} step={0.05} value={conf} onChange={(e) => setConf(+e.target.value)} className="block w-40" /></label>
          <input className="input !w-48" placeholder="Classes (e.g. person,car)" value={classes} onChange={(e) => setClasses(e.target.value)} />
          <button className="btn-primary" disabled={!file || busy} onClick={run}>{busy ? <Spinner /> : null}Run detection</button>
        </div>
        {err && <div className="mt-3"><ErrorBox msg={err} /></div>}
      </Card>
      {!orig ? <Card><Empty icon={ImageUp} text="Upload an image to run real YOLO detection on it." /></Card> : (
        <div className="grid gap-4 lg:grid-cols-2">
          <Card title="Original"><img src={orig} className="w-full rounded-xl" /></Card>
          <Card title="Processed" right={res && <button className="btn-ghost !py-1" onClick={() => download(res.annotated_url, `visionx_${res.id}.jpg`)}><Download size={14} />Download</button>}>
            {out ? <img src={out} className="w-full rounded-xl" /> : <Empty icon={busy ? Spinner : ImageUp} text={busy ? "Processing…" : "Run detection to see results."} />}
          </Card>
        </div>)}
      {res && <Card title={`Detected objects (${res.detections.length}) · ${res.summary.latency_ms} ms · model ${res.model}`}>
        {res.detections.length === 0 ? <Empty icon={ImageUp} text="No objects detected yet. Try lowering the confidence threshold." /> :
          <ul className="grid gap-1 text-sm sm:grid-cols-2">{(res.detections as Det[]).map((d, i) => <li key={i} className="flex justify-between rounded-lg bg-white/5 px-3 py-1.5"><span>{d.label}</span><span className="text-slate-400">{(d.confidence * 100).toFixed(1)}%</span></li>)}</ul>}
      </Card>}
    </div>);
}
