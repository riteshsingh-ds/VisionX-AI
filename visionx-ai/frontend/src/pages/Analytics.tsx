import { useEffect, useState } from "react";
import { BarChart, Bar, CartesianGrid, Cell, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { BarChart3 } from "lucide-react";
import { json, Summary } from "../services/api";
import { Card, Empty, ErrorBox } from "../components/ui";

const COLORS = ["#4f8cff", "#8b5cf6", "#22d3ee", "#f472b6", "#34d399", "#fbbf24"];
export default function Analytics({ go }: { go: (p: string) => void }) {
  const [s, setS] = useState<Summary | null>(null); const [c, setC] = useState<any>(null); const [err, setErr] = useState("");
  useEffect(() => { Promise.all([json<Summary>("/api/analytics/summary"), json<any>("/api/analytics/charts")]).then(([a, b]) => { setS(a); setC(b); }).catch((e) => setErr(e.message)); }, []);
  if (err) return <ErrorBox msg={err} />; if (!s || !c) return <p className="text-slate-400">Loading…</p>;
  if (s.total_detections === 0) return <Card><Empty icon={BarChart3} text="Analytics will appear after your first detection session." action={<button className="btn-primary" onClick={() => go("image")}>Start a detection</button>} /></Card>;
  const pie = Object.entries(s.by_class).map(([name, value]) => ({ name, value })); const src = Object.entries(c.by_source).map(([name, value]) => ({ name, value }));
  const tip = { contentStyle: { background: "#0a1128", border: "1px solid rgba(255,255,255,.1)", borderRadius: 12 } };
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <Card title="Detections over time"><div className="h-64"><ResponsiveContainer><LineChart data={c.timeline}><CartesianGrid stroke="rgba(255,255,255,.06)" /><XAxis dataKey="date" stroke="#64748b" fontSize={11} /><YAxis stroke="#64748b" fontSize={11} /><Tooltip {...tip} /><Line dataKey="count" stroke="#4f8cff" strokeWidth={2} dot={false} /></LineChart></ResponsiveContainer></div></Card>
      <Card title="Object categories"><div className="h-64"><ResponsiveContainer><PieChart><Pie data={pie} dataKey="value" nameKey="name" innerRadius={55} outerRadius={90} label>{pie.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}</Pie><Tooltip {...tip} /></PieChart></ResponsiveContainer></div></Card>
      <Card title="Confidence distribution (≥50%)"><div className="h-64"><ResponsiveContainer><BarChart data={c.confidence}><CartesianGrid stroke="rgba(255,255,255,.06)" /><XAxis dataKey="range" stroke="#64748b" fontSize={11} /><YAxis stroke="#64748b" fontSize={11} /><Tooltip {...tip} /><Bar dataKey="count" fill="#8b5cf6" radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer></div></Card>
      <Card title="Sessions by source"><div className="h-64"><ResponsiveContainer><BarChart data={src}><CartesianGrid stroke="rgba(255,255,255,.06)" /><XAxis dataKey="name" stroke="#64748b" fontSize={11} /><YAxis allowDecimals={false} stroke="#64748b" fontSize={11} /><Tooltip {...tip} /><Bar dataKey="value" fill="#22d3ee" radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer></div></Card>
    </div>);
}
