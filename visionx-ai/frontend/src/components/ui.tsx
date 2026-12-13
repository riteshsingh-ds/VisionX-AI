import { ComponentType, ReactNode } from "react";
import { LucideIcon } from "lucide-react";

export const Card = ({ title, children, right, className = "" }: { title?: string; children: ReactNode; right?: ReactNode; className?: string }) => (
  <section className={`glass p-4 ${className}`}>
    {(title || right) && <div className="mb-3 flex items-center justify-between"><h3 className="text-sm font-semibold text-white">{title}</h3>{right}</div>}
    {children}
  </section>
);
export const Metric = ({ icon: Icon, label, value }: { icon: LucideIcon; label: string; value: ReactNode }) => (
  <div className="glass flex items-center gap-3 p-4 transition hover:border-neon/40">
    <div className="rounded-xl bg-gradient-to-br from-neon/30 to-violet/30 p-2.5"><Icon size={20} className="text-sky-300" /></div>
    <div><div className="text-2xl font-semibold text-white">{value}</div><div className="text-xs text-slate-400">{label}</div></div>
  </div>
);
export const Empty = ({ icon: Icon, text, action }: { icon: ComponentType<any>; text: string; action?: ReactNode }) => (
  <div className="flex flex-col items-center justify-center gap-3 py-10 text-center text-slate-400">
    <Icon size={34} className="text-neon/70" /><p className="max-w-xs text-sm">{text}</p>{action}
  </div>
);
export const ErrorBox = ({ msg }: { msg: string }) => <div className="rounded-xl border border-red-500/30 bg-red-500/10 px-3 py-2 text-sm text-red-300">{msg}</div>;
export const Badge = ({ tone, children }: { tone: "green" | "red" | "amber" | "blue" | "gray"; children: ReactNode }) => {
  const c = { green: "text-emerald-300 bg-emerald-500/15", red: "text-red-300 bg-red-500/15", amber: "text-amber-300 bg-amber-500/15", blue: "text-sky-300 bg-sky-500/15", gray: "text-slate-300 bg-white/10" }[tone];
  return <span className={`rounded-full px-2 py-0.5 text-xs ${c}`}>{children}</span>;
};
export const sevTone = (s: string) => (s === "high" ? "red" : s === "medium" ? "amber" : "blue") as "red" | "amber" | "blue";
export const Spinner = () => <div className="h-4 w-4 animate-spin rounded-full border-2 border-white/20 border-t-neon" />;
