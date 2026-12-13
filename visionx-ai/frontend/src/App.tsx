import { useEffect, useState } from "react";
import { BarChart3, Bell, Camera, Cpu, Eye, History as HistIcon, ImageUp, Info, LayoutDashboard, LogOut, Menu, MapPin, Settings as Cog, Shield, Film, Video } from "lucide-react";
import Login from "./pages/Login"; import Overview from "./pages/Overview"; import ImageDetect from "./pages/ImageDetect";
import VideoAnalysis from "./pages/VideoAnalysis"; import LiveDetection from "./pages/LiveDetection"; import { AlertsCenter, History } from "./pages/Lists";
import Zones from "./pages/Zones"; import Cameras from "./pages/Cameras"; import Analytics from "./pages/Analytics"; import Models from "./pages/Models"; import Admin from "./pages/Admin"; import { About, Settings } from "./pages/Info";
import { api, API_BASE, getTokens, setTokens } from "./services/api";

const NAV = [
  { id: "overview", label: "Overview", icon: LayoutDashboard }, { id: "live", label: "Live Detection", icon: Video },
  { id: "image", label: "Image Detection", icon: ImageUp }, { id: "video", label: "Video Analysis", icon: Film },
  { id: "cameras", label: "Camera Management", icon: Camera }, { id: "zones", label: "Restricted Zones", icon: MapPin },
  { id: "alerts", label: "Alerts Center", icon: Bell }, { id: "analytics", label: "Analytics", icon: BarChart3 },
  { id: "models", label: "Model Management", icon: Cpu }, { id: "history", label: "History & Reports", icon: HistIcon },
  { id: "settings", label: "Settings", icon: Cog }, { id: "about", label: "About VisionX AI", icon: Info },
];
export default function App() {
  const [authed, setAuthed] = useState(!!getTokens()); const [page, setPage] = useState(location.hash.slice(1) || "overview"); const [open, setOpen] = useState(false);
  const [me, setMe] = useState<{ email: string; role: string } | null>(null); const [online, setOnline] = useState<boolean | null>(null);
  useEffect(() => { const f = () => setAuthed(false); window.addEventListener("visionx-logout", f); const h = () => setPage(location.hash.slice(1) || "overview"); window.addEventListener("hashchange", h); return () => { window.removeEventListener("visionx-logout", f); window.removeEventListener("hashchange", h); }; }, []);
  useEffect(() => { if (!authed) return; api("/api/auth/me").then((r) => r.ok && r.json()).then(setMe).catch(() => {});
    const ping = () => fetch("/api/health").then((r) => r.ok && r.headers.get("content-type")?.includes("json") ? r.json() : Promise.reject()).then((j) => setOnline(j.status === "ok")).catch(() => setOnline(false)); ping(); const t = setInterval(ping, 15000); return () => clearInterval(t); }, [authed]);
  const go = (p: string) => { location.hash = p; setOpen(false); };
  if (!authed) return <Login onDone={() => setAuthed(true)} />;
  async function logout() { const t = getTokens(); if (t) await fetch("/api/auth/logout", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ refresh_token: t.refresh_token }) }).catch(() => {}); setTokens(null); setAuthed(false); }
  const admin = me?.role === "admin";
  const nav = admin ? [...NAV, { id: "admin", label: "Founder / Admin", icon: Shield }] : NAV;
  const View = { overview: <Overview go={go} />, live: <LiveDetection />, image: <ImageDetect />, video: <VideoAnalysis />, alerts: <AlertsCenter />, history: <History />, cameras: <Cameras go={go} />, zones: <Zones />, analytics: <Analytics go={go} />, models: <Models admin={admin} />, settings: <Settings />, about: <About />, admin: admin ? <Admin /> : <Overview go={go} /> }[page] ?? <Overview go={go} />;
  return (
    <div className="flex min-h-screen">
      <aside className={`glass fixed inset-y-2 left-2 z-30 flex w-60 flex-col p-3 transition-transform lg:static lg:m-2 lg:translate-x-0 ${open ? "translate-x-0" : "-translate-x-[110%]"}`}>
        <div className="mb-5 flex items-center gap-2 px-2 pt-1"><div className="rounded-xl bg-gradient-to-br from-neon to-violet p-2"><Eye size={18} className="text-white" /></div><span className="text-lg font-bold text-white">VisionX AI</span></div>
        <nav className="flex-1 space-y-1 overflow-y-auto">{nav.map((n) => <button key={n.id} onClick={() => go(n.id)} className={`flex w-full items-center gap-3 rounded-xl px-3 py-2 text-sm transition ${page === n.id ? "bg-neon/20 text-white shadow-[inset_0_0_0_1px_rgba(79,140,255,.4)]" : "text-slate-400 hover:bg-white/5 hover:text-white"}`}><n.icon size={17} />{n.label}</button>)}</nav>
        <div className="border-t border-white/10 pt-3 text-[11px] text-slate-500">Founded &amp; Developed by<br /><span className="text-slate-300">Ritesh Kumar Singh</span></div>
      </aside>
      <div className="min-w-0 flex-1 p-3 lg:pl-1">
        <header className="glass mb-4 flex items-center justify-between px-4 py-2.5">
          <button className="lg:hidden" onClick={() => setOpen(!open)} aria-label="Menu"><Menu /></button>
          <h2 className="text-sm font-semibold text-white">{nav.find((n) => n.id === page)?.label}</h2>
          <div className="flex items-center gap-3 text-xs">
            <span className="flex items-center gap-1.5"><span className={`h-2 w-2 rounded-full ${online ? "bg-emerald-400" : online === false ? "bg-red-400" : "bg-slate-500"}`} />{online ? "Backend online" : online === false ? "Backend offline" : "Checking…"}</span>
            <span className="hidden text-slate-400 sm:inline">{me?.email}{me?.role === "admin" ? " · admin" : ""}</span>
            <button className="btn-ghost !px-2 !py-1" onClick={logout}><LogOut size={14} /></button>
          </div>
        </header>
        <main>{View}</main>
        <footer className="mt-8 pb-4 text-center text-[11px] text-slate-500">VisionX AI · Founded &amp; Developed by Ritesh Kumar Singh · Process only cameras you are authorized to use.</footer>
      </div>
    </div>);
}
