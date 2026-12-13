import { useEffect, useRef, useState } from "react";
import { Camera as Cam, Eye, Trash2, Wifi } from "lucide-react";
import { api, getTokens, json, wsUrl } from "../services/api";
import { Badge, Card, Empty, ErrorBox } from "../components/ui";

type C = { id: number; name: string; source_type: string; source: string; status: string };
export default function Cameras({ go }: { go: (p: string) => void }) {
  const [cams, setCams] = useState<C[]>([]); const [name, setName] = useState(""); const [type, setType] = useState("stream"); const [src, setSrc] = useState(""); const [err, setErr] = useState(""); const [msg, setMsg] = useState("");
  const [watch, setWatch] = useState<number | null>(null); const [frame, setFrame] = useState(""); const [wstat, setWstat] = useState(""); const ws = useRef<WebSocket | null>(null);
  const load = () => json<C[]>("/api/cameras").then(setCams).catch((e) => setErr(e.message)); useEffect(() => { load(); return () => ws.current?.close(); }, []);
  async function add() { setErr(""); const r = await api("/api/cameras", { method: "POST", body: JSON.stringify({ name, source_type: type, source: src }) });
    if (!r.ok) { const j = await r.json().catch(() => ({})); return setErr(typeof j.detail === "string" ? j.detail : "Invalid camera details"); } setName(""); setSrc(""); load(); }
  async function test(id: number) { setMsg("Testing…"); const j = await json<{ detail: string }>(`/api/cameras/${id}/test`, { method: "POST" }); setMsg(j.detail); load(); }
  function stopWatch() { ws.current?.close(); ws.current = null; setWatch(null); setFrame(""); setWstat(""); }
  function startWatch(id: number) {
    stopWatch(); setWatch(id); setWstat("Connecting…");
    const s = new WebSocket(wsUrl(`/api/ws/camera/${id}?token=${getTokens()?.access_token}`)); ws.current = s;
    s.onmessage = (e) => { const d = JSON.parse(e.data); if (d.image) { setFrame("data:image/jpeg;base64," + d.image); setWstat(`Live · ${d.detections.length} objects`); } else setWstat(d.status === "reconnecting" ? `Connection problem, reconnecting (attempt ${d.attempt})…` : d.detail || d.status); };
    s.onclose = () => setWstat((x) => (x.startsWith("Live") ? "Disconnected" : x));
  }
  return (
    <div className="space-y-4">
      <Card title="Add camera">
        <div className="flex flex-wrap gap-2">
          <input className="input !w-44" placeholder="Camera name" value={name} onChange={(e) => setName(e.target.value)} />
          <select className="input !w-40" value={type} onChange={(e) => setType(e.target.value)}><option value="stream">IP/CCTV stream</option><option value="webcam">Browser webcam</option></select>
          {type === "stream" && <input className="input !w-72" placeholder="rtsp://user:pass@host:554/path" value={src} onChange={(e) => setSrc(e.target.value)} />}
          <button className="btn-primary" disabled={!name || (type === "stream" && !src)} onClick={add}>Add</button>
        </div>
        <p className="mt-2 text-[11px] text-slate-500">Stream credentials are encrypted at rest and never shown again. Only add cameras you are authorized to monitor.</p>
        {err && <div className="mt-2"><ErrorBox msg={err} /></div>}
      </Card>
      <Card title="Cameras" right={msg && <span className="text-xs text-slate-400">{msg}</span>}>
        {cams.length === 0 ? <Empty icon={Cam} text="Connect a camera to begin live intelligence." /> :
          <ul className="space-y-2">{cams.map((c) => <li key={c.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-white/5 px-3 py-2 text-sm">
            <div>{c.name}<div className="text-xs text-slate-500">{c.source}</div></div>
            <div className="flex items-center gap-2"><Badge tone={c.status === "online" ? "green" : c.status === "offline" ? "red" : "gray"}>{c.status === "unknown" ? "not tested" : c.status}</Badge>
              {c.source_type === "stream" ? <><button className="btn-ghost !py-1" onClick={() => test(c.id)}><Wifi size={13} />Test</button><button className="btn-ghost !py-1" onClick={() => startWatch(c.id)}><Eye size={13} />Watch</button></>
                : <button className="btn-ghost !py-1" onClick={() => go("live")}>Open live</button>}
              <button onClick={async () => { await api(`/api/cameras/${c.id}`, { method: "DELETE" }); if (watch === c.id) stopWatch(); load(); }}><Trash2 size={15} /></button></div></li>)}</ul>}
      </Card>
      {watch && <Card title="Stream (processed on server)" right={<button className="btn-ghost !py-1" onClick={stopWatch}>Close</button>}>
        {frame ? <img src={frame} className="w-full rounded-xl" /> : <Empty icon={Cam} text={wstat} />}<p className="mt-2 text-xs text-slate-400">{wstat}</p></Card>}
    </div>);
}
