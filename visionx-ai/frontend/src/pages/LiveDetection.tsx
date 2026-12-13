import { useEffect, useRef, useState } from "react";
import { Maximize, Pause, Play, Square, VideoOff, Video } from "lucide-react";
import { BoxOverlay } from "../components/Boxes";
import { Badge, Card, ErrorBox } from "../components/ui";
import { Det, getTokens, wsUrl } from "../services/api";

type State = "idle" | "starting" | "live" | "unavailable";
export default function LiveDetection() {
  const video = useRef<HTMLVideoElement>(null); const box = useRef<HTMLDivElement>(null);
  const ws = useRef<WebSocket | null>(null); const stream = useRef<MediaStream | null>(null); const paused = useRef(false);
  const [state, setState] = useState<State>("idle"); const [problem, setProblem] = useState("");
  const [conf, setConf] = useState(0.4); const [track, setTrack] = useState(true); const [classes, setClasses] = useState(""); const [showBoxes, setShowBoxes] = useState(true); const [isPaused, setPaused] = useState(false);
  const [dets, setDets] = useState<Det[]>([]); const [size, setSize] = useState<[number, number]>([1, 1]);
  const [m, setM] = useState({ fps: 0, lat: 0, uniq: 0, counts: {} as Record<string, number> });

  function stop() {
    ws.current?.close(); ws.current = null; stream.current?.getTracks().forEach((t) => t.stop()); stream.current = null;
    if (video.current) video.current.srcObject = null; setDets([]); setPaused(false); paused.current = false; setState("idle");
  }
  useEffect(() => stop, []);

  async function start() {
    setProblem(""); setState("starting");
    try {
      if (!navigator.mediaDevices?.getUserMedia) throw new Error("This browser/connection does not allow camera access (HTTPS or localhost required).");
      stream.current = await navigator.mediaDevices.getUserMedia({ video: { width: 1280, height: 720 }, audio: false });
    } catch (e: any) {
      const n = e?.name; setProblem(n === "NotAllowedError" ? "Camera permission was denied. Allow camera access in your browser and reconnect."
        : n === "NotFoundError" ? "No camera was found on this device." : n === "NotReadableError" ? "The camera is in use by another application." : e.message || "Could not open the camera.");
      return setState("unavailable");
    }
    video.current!.srcObject = stream.current; await video.current!.play();
    const q = new URLSearchParams({ token: getTokens()?.access_token ?? "", conf: String(conf), track: String(track) }); if (classes.trim()) q.set("classes", classes);
    const sock = new WebSocket(wsUrl(`/api/ws/live?${q}`)); ws.current = sock; sock.binaryType = "arraybuffer";
    const cap = document.createElement("canvas");
    const sendFrame = () => {
      const v = video.current; if (!v || sock.readyState !== 1) return;
      if (paused.current || v.videoWidth === 0) return void setTimeout(sendFrame, 100);
      const s = Math.min(1, 640 / v.videoWidth); cap.width = v.videoWidth * s; cap.height = v.videoHeight * s;
      cap.getContext("2d")!.drawImage(v, 0, 0, cap.width, cap.height); cap.toBlob((b) => b && sock.readyState === 1 && sock.send(b), "image/jpeg", 0.7);
    };
    sock.onopen = () => { setState("live"); sendFrame(); };
    sock.onmessage = (ev) => {
      const d = JSON.parse(ev.data); if (d.error) return sendFrame();
      setDets(d.detections); setSize(d.image_size); setM({ fps: d.fps_measured, lat: d.latency_ms, uniq: d.unique_tracked, counts: d.counts }); sendFrame();
    };
    const lost = () => { if (ws.current === sock) { setProblem("Connection to the detection server was lost. Check that the backend is running and your session is valid."); stop(); setState("unavailable"); } };
    sock.onclose = lost; sock.onerror = lost;
  }
  const togglePause = () => { paused.current = !paused.current; setPaused(paused.current); };
  const live = state === "live";
  return (
    <div className="grid gap-4 lg:grid-cols-[1fr_300px]">
      <div className="space-y-4">
        <Card title="Live detection" right={<Badge tone={live ? (isPaused ? "amber" : "green") : "gray"}>{live ? (isPaused ? "paused" : "processing") : "not connected"}</Badge>}>
          <div ref={box} className="relative aspect-video overflow-hidden rounded-xl bg-black">
            <video ref={video} muted playsInline className={`h-full w-full object-contain ${live || state === "starting" ? "" : "hidden"}`} />
            {live && <BoxOverlay dets={dets} srcW={size[0]} srcH={size[1]} visible={showBoxes && !isPaused} />}
            {!live && state !== "starting" && (
              <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 p-6 text-center">
                <VideoOff size={38} className={state === "unavailable" ? "text-red-400" : "text-neon/70"} />
                <p className="max-w-sm text-sm text-slate-300">{state === "unavailable" ? problem : "Connect a camera to begin live intelligence."}</p>
                <button className="btn-primary" onClick={start}>{state === "unavailable" ? "Reconnect" : "Start detection"}</button>
              </div>)}
            {state === "starting" && <div className="absolute inset-0 flex items-center justify-center text-sm text-slate-300">Opening camera…</div>}
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            <button className="btn-primary" disabled={live || state === "starting"} onClick={start}><Play size={14} />Start</button>
            <button className="btn-ghost" disabled={!live} onClick={togglePause}>{isPaused ? <Play size={14} /> : <Pause size={14} />}{isPaused ? "Resume" : "Pause"}</button>
            <button className="btn-ghost" disabled={!live && state !== "starting"} onClick={stop}><Square size={14} />Stop</button>
            <button className="btn-ghost" onClick={() => box.current?.requestFullscreen?.()}><Maximize size={14} />Fullscreen</button>
            <label className="btn-ghost cursor-pointer"><input type="checkbox" checked={showBoxes} onChange={(e) => setShowBoxes(e.target.checked)} />Boxes</label>
          </div>
          {state === "unavailable" && live === false && problem && <div className="mt-3"><ErrorBox msg={problem} /></div>}
        </Card>
        <Card title="Detected objects">
          {!live ? <p className="text-sm text-slate-400">Start detection to see objects.</p> : dets.length === 0 ? <p className="text-sm text-slate-400">No objects detected yet.</p> :
            <ul className="grid gap-1 text-sm sm:grid-cols-2">{dets.map((d, i) => <li key={i} className="flex justify-between rounded-lg bg-white/5 px-3 py-1.5"><span>{d.track_id != null && `#${d.track_id} `}{d.label}</span><span className="text-slate-400">{(d.confidence * 100).toFixed(0)}%</span></li>)}</ul>}
        </Card>
      </div>
      <div className="space-y-4">
        <Card title="Performance (measured)">
          <dl className="space-y-2 text-sm"><Row k="Processing FPS" v={live ? m.fps : "—"} /><Row k="Inference latency" v={live ? `${m.lat} ms` : "—"} /><Row k="Unique tracked" v={live ? m.uniq : "—"} /></dl>
          <p className="mt-2 text-[11px] text-slate-500">Measured end-to-end on this connection. No target FPS is promised.</p>
        </Card>
        <Card title="Live counters">
          {!live || Object.keys(m.counts).length === 0 ? <p className="text-sm text-slate-400">No objects detected yet.</p> :
            <ul className="space-y-1 text-sm">{Object.entries(m.counts).map(([k, v]) => <li key={k} className="flex justify-between"><span>{k}</span><span className="text-white">{v}</span></li>)}</ul>}
        </Card>
        <Card title="Settings (apply on next start)">
          <label className="text-xs text-slate-400">Confidence {Math.round(conf * 100)}%<input type="range" min={0.05} max={0.95} step={0.05} value={conf} disabled={live} onChange={(e) => setConf(+e.target.value)} className="block w-full" /></label>
          <label className="mt-2 flex items-center gap-2 text-sm"><input type="checkbox" checked={track} disabled={live} onChange={(e) => setTrack(e.target.checked)} />Multi-object tracking</label>
          <input className="input mt-2" placeholder="Classes (e.g. person,car)" disabled={live} value={classes} onChange={(e) => setClasses(e.target.value)} />
        </Card>
      </div>
    </div>);
}
const Row = ({ k, v }: { k: string; v: any }) => <div className="flex justify-between"><dt className="text-slate-400">{k}</dt><dd className="text-white">{v}</dd></div>;
