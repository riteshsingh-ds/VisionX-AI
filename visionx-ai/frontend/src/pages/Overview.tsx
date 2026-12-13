import { useEffect, useState } from "react";
import { Activity, BellRing, Eye, Layers, ScanSearch } from "lucide-react";
import { Alert, json, Session, Summary } from "../services/api";
import { Badge, Card, Empty, ErrorBox, Metric, sevTone } from "../components/ui";

export default function Overview({ go }: { go: (p: string) => void }) {
  const [s, setS] = useState<Summary | null>(null); const [sess, setSess] = useState<Session[]>([]); const [al, setAl] = useState<Alert[]>([]); const [err, setErr] = useState("");
  useEffect(() => { Promise.all([json<Summary>("/api/analytics/summary"), json<Session[]>("/api/sessions?limit=5"), json<Alert[]>("/api/alerts?limit=5")])
    .then(([a, b, c]) => { setS(a); setSess(b); setAl(c); }).catch((e) => setErr(e.message)); }, []);
  if (err) return <ErrorBox msg={err} />;
  if (!s) return <p className="text-slate-400">Loading…</p>;
  const classes = Object.entries(s.by_class).sort((a, b) => b[1] - a[1]); const max = Math.max(1, ...classes.map((c) => c[1]));
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
        <Metric icon={ScanSearch} label="Total detections" value={s.total_detections} />
        <Metric icon={Layers} label="Detection sessions" value={s.sessions} />
        <Metric icon={Eye} label="Unique tracked objects" value={s.unique_tracked_objects} />
        <Metric icon={BellRing} label="Alerts generated" value={s.alerts} />
        <Metric icon={Activity} label="Avg. confidence" value={s.avg_confidence == null ? "—" : (s.avg_confidence * 100).toFixed(1) + "%"} />
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Object category distribution">
          {classes.length === 0 ? <Empty icon={ScanSearch} text="Analytics will appear after your first detection session." action={<button className="btn-primary" onClick={() => go("image")}>Start a detection</button>} /> :
            <div className="space-y-2">{classes.map(([k, v]) => (
              <div key={k}><div className="mb-1 flex justify-between text-xs"><span>{k}</span><span className="text-slate-400">{v}</span></div>
                <div className="h-2 rounded-full bg-white/10"><div className="h-2 rounded-full bg-gradient-to-r from-neon to-violet" style={{ width: `${(v / max) * 100}%` }} /></div></div>))}</div>}
        </Card>
        <Card title="Recent alerts">
          {al.length === 0 ? <Empty icon={BellRing} text="All clear. No alerts recorded." /> :
            <ul className="space-y-2">{al.map((a) => <li key={a.id} className="flex items-center justify-between gap-2 text-sm"><span>{a.message}</span><Badge tone={sevTone(a.severity)}>{a.severity}</Badge></li>)}</ul>}
        </Card>
      </div>
      <Card title="Recent sessions">
        {sess.length === 0 ? <Empty icon={Layers} text="No objects detected yet." /> :
          <ul className="divide-y divide-white/5">{sess.map((x) => <li key={x.id} className="flex items-center justify-between py-2 text-sm">
            <span>#{x.id} · {x.source_type} · {x.source_name}</span><Badge tone={x.status === "done" ? "green" : x.status === "failed" ? "red" : "amber"}>{x.status}</Badge></li>)}</ul>}
      </Card>
    </div>);
}
