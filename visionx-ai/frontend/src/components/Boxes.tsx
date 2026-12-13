import { useEffect, useRef } from "react";
import { Det } from "../services/api";

/** Draws REAL detection boxes (from the backend) over an element of known pixel size. */
export function drawBoxes(canvas: HTMLCanvasElement, dets: Det[], srcW: number, srcH: number) {
  const ctx = canvas.getContext("2d")!; ctx.clearRect(0, 0, canvas.width, canvas.height);
  const sx = canvas.width / srcW, sy = canvas.height / srcH;
  ctx.lineWidth = 2; ctx.font = "12px Inter, sans-serif";
  for (const d of dets) {
    const [x1, y1, x2, y2] = d.xyxy; ctx.strokeStyle = "#4f8cff"; ctx.strokeRect(x1 * sx, y1 * sy, (x2 - x1) * sx, (y2 - y1) * sy);
    const t = `${d.track_id != null ? "#" + d.track_id + " " : ""}${d.label} ${(d.confidence * 100).toFixed(0)}%`;
    const w = ctx.measureText(t).width + 8; ctx.fillStyle = "#4f8cff"; ctx.fillRect(x1 * sx, Math.max(0, y1 * sy - 18), w, 18);
    ctx.fillStyle = "#fff"; ctx.fillText(t, x1 * sx + 4, Math.max(12, y1 * sy - 5));
  }
}
export function BoxOverlay({ dets, srcW, srcH, visible = true }: { dets: Det[]; srcW: number; srcH: number; visible?: boolean }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const c = ref.current; if (!c) return;
    const p = c.parentElement!; c.width = p.clientWidth; c.height = p.clientHeight;
    if (visible) drawBoxes(c, dets, srcW, srcH); else c.getContext("2d")!.clearRect(0, 0, c.width, c.height);
  }, [dets, srcW, srcH, visible]);
  return <canvas ref={ref} className="pointer-events-none absolute inset-0 h-full w-full" />;
}
