import { useEffect, useRef, useState } from "react";
import { Download, Film } from "lucide-react";
import { api, blobUrl, download, json, Session } from "../services/api";
import { Badge, Card, Empty, ErrorBox, Spinner } from "../components/ui";

export default function VideoAnalysis() {
  const [file, setFile] = useState<File | null>(null); const [conf, setConf] = useState(0.4); const [skip, setSkip] = useState(2); const [line, setLine] = useState("");
  const [sess, setSess] = useState<Session | null>(null); const [vid, setVid] = useState(""); const [err, setErr] = useState(""); const timer = useRef<number>();
  useEffect(() => () => clearInterval(timer.current), []);
  async function start() {
    if (!file) return; setErr(""); setSess(null); setVid("");
    const fd = new FormData(); fd.append("file", file); fd.append("conf", String(conf)); fd.append("frame_skip", String(skip)); if (line.trim()) fd.append("line", line);
    const r = await api("/api/detect/video", { method: "POST", body: fd }); const j = await r.json();
    if (!r.ok) return setErr(typeof j.detail === "string" ? j.detail : "Upload failed");
    clearInterval(timer.current);
    timer.current = window.setInterval(async () => {
      try { const s = await json<Session>(`/api/sessions/${j.session_id}`); setSess(s);
        if (s.status === "done" || s.status === "failed") { clearInterval(timer.current); if (s.status === "done") setVid(await blobUrl(`/api/sessions/${s.id}/output`)); } } catch (e: any) { setErr(e.message); clearInterval(timer.current); }
    }, 1500);
  }
  const sm = sess?.summary;
  return (
    <div className="space-y-4">
      <Card title="Video analysis">
        <div className="flex flex-wrap items-end gap-3">
          <label className="btn-ghost cursor-pointer"><Film size={16} />{file ? file.name : "Choose video"}<input hidden type="file" accept=".mp4,.avi,.mov,.mkv,.webm" onChange={(e) => setFile(e.target.files?.[0] ?? null)} /></label>
          <label className="text-xs text-slate-400">Confidence {Math.round(conf * 100)}%<input type="range" min={0.05} max={0.95} step={0.05} value={conf} onChange={(e) => setConf(+e.target.value)} className="block w-36" /></label>
          <label className="text-xs text-slate-400">Process every Nth frame<input className="input !w-24" type="number" min={1} max={60} value={skip} onChange={(e) => setSkip(Math.max(1, +e.target.value))} /></label>
          <input className="input !w-56" placeholder="Count line x1,y1,x2,y2 (optional)" value={line} onChange={(e) => setLine(e.target.value)} />
          <button className="btn-primary" disabled={!file || sess?.status === "running"} onClick={start}>Process video</button>
        </div>
        {err && <div className="mt-3"><ErrorBox msg={err} /></div>}
      </Card>
      {!sess ? <Card><Empty icon={Film} text="Upload a video to track and count objects frame by frame." /></Card> : (
        <Card title={`Session #${sess.id}`} right={<Badge tone={sess.status === "done" ? "green" : sess.status === "failed" ? "red" : "amber"}>{sess.status}</Badge>}>
          {(sess.status === "running" || sess.status === "queued") && <div className="flex items-center gap-3 text-sm"><Spinner />Processing… {Math.round(sess.progress * 100)}%</div>}
          {sess.status === "failed" && <ErrorBox msg={sess.error ?? "Processing failed"} />}
          {sess.status === "done" && sm && <div className="space-y-3">
            {vid && <video src={vid} controls className="w-full rounded-xl" />}
            <div className="grid grid-cols-2 gap-2 text-sm sm:grid-cols-4">
              <Stat l="Frames processed" v={sm.frames_processed} /><Stat l="Total detections" v={sm.total_detections} />
              <Stat l="Unique tracked" v={Object.entries(sm.unique_tracked || {}).map(([k, v]) => `${k}: ${v}`).join(", ") || "—"} />
              <Stat l="Line crossings in / out" v={sm.line_crossing ? `${sm.line_crossing.in} / ${sm.line_crossing.out}` : "no line set"} />
            </div>
            <div className="flex gap-2">
              <button className="btn-ghost" onClick={() => download(`/api/sessions/${sess.id}/output`, `visionx_${sess.id}.mp4`)}><Download size={14} />Video</button>
              <button className="btn-ghost" onClick={() => download(`/api/sessions/${sess.id}/report?format=csv`, `visionx_${sess.id}.csv`)}><Download size={14} />CSV</button>
              <button className="btn-ghost" onClick={() => download(`/api/sessions/${sess.id}/report?format=json`, `visionx_${sess.id}.json`)}><Download size={14} />JSON</button>
            </div></div>}
        </Card>)}
    </div>);
}
const Stat = ({ l, v }: { l: string; v: any }) => <div className="rounded-xl bg-white/5 p-3"><div className="text-xs text-slate-400">{l}</div><div className="font-medium text-white">{v}</div></div>;
