import { useEffect, useState } from "react";
import { BellRing, Download, History as HistoryIcon } from "lucide-react";
import { Alert, download, json, Session } from "../services/api";
import { Badge, Card, Empty, ErrorBox, sevTone } from "../components/ui";

export function AlertsCenter() {
  const [al, setAl] = useState<Alert[] | null>(null); const [err, setErr] = useState("");
  useEffect(() => { json<Alert[]>("/api/alerts?limit=200").then(setAl).catch((e) => setErr(e.message)); }, []);
  if (err) return <ErrorBox msg={err} />;
  return <Card title="Alerts center">{!al ? <p className="text-slate-400">Loading…</p> : al.length === 0 ? <Empty icon={BellRing} text="All clear. No alerts recorded." /> :
    <ul className="divide-y divide-white/5">{al.map((a) => <li key={a.id} className="flex items-center justify-between gap-3 py-2 text-sm">
      <div><div>{a.message}</div><div className="text-xs text-slate-500">{new Date(a.created_at).toLocaleString()} · session #{a.session_id}</div></div><Badge tone={sevTone(a.severity)}>{a.severity}</Badge></li>)}</ul>}</Card>;
}
export function History() {
  const [s, setS] = useState<Session[] | null>(null); const [err, setErr] = useState("");
  useEffect(() => { json<Session[]>("/api/sessions?limit=200").then(setS).catch((e) => setErr(e.message)); }, []);
  if (err) return <ErrorBox msg={err} />;
  return <Card title="Detection history & reports">{!s ? <p className="text-slate-400">Loading…</p> : s.length === 0 ? <Empty icon={HistoryIcon} text="No objects detected yet." /> :
    <ul className="divide-y divide-white/5">{s.map((x) => <li key={x.id} className="flex flex-wrap items-center justify-between gap-2 py-2 text-sm">
      <div>#{x.id} · {x.source_type} · {x.source_name}<div className="text-xs text-slate-500">{new Date(x.created_at).toLocaleString()} · {x.summary?.total_detections ?? 0} detections · {x.model}</div></div>
      <div className="flex items-center gap-2"><Badge tone={x.status === "done" ? "green" : x.status === "failed" ? "red" : "amber"}>{x.status}</Badge>
        <button className="btn-ghost !py-1" onClick={() => download(`/api/sessions/${x.id}/report?format=csv`, `visionx_${x.id}.csv`)}><Download size={13} />CSV</button>
        <button className="btn-ghost !py-1" onClick={() => download(`/api/sessions/${x.id}/report?format=json`, `visionx_${x.id}.json`)}><Download size={13} />JSON</button>
        <button className="btn-ghost !py-1" onClick={() => download(`/api/sessions/${x.id}/report?format=pdf`, `visionx_${x.id}.pdf`)}><Download size={13} />PDF</button></div></li>)}</ul>}</Card>;
}
