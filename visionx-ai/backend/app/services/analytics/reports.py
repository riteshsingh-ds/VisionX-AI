import csv, io, json
from collections import Counter

def build_csv(sid: int, ev) -> str:
    buf = io.StringIO(); w = csv.writer(buf)
    w.writerow(["session_id", "frame", "label", "confidence", "track_id", "x1", "y1", "x2", "y2", "timestamp_utc"])
    for e in ev: w.writerow([sid, e.frame_index, e.label, round(e.confidence, 4), e.track_id, round(e.x1, 1), round(e.y1, 1), round(e.x2, 1), round(e.y2, 1), e.created_at.isoformat()])
    return buf.getvalue()

def build_pdf(s, ev, al) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    buf = io.BytesIO(); st = getSampleStyleSheet(); doc = SimpleDocTemplate(buf, pagesize=A4)
    el = [Paragraph("VisionX AI - Detection Report", st["Title"]), Paragraph("Founded &amp; Developed by Ritesh Kumar Singh", st["Normal"]), Spacer(1, 12),
          Paragraph(f"Session #{s.id} | {s.source_type} | {s.source_name} | model: {s.model_name} | {s.created_at:%Y-%m-%d %H:%M UTC}", st["Normal"]), Spacer(1, 8),
          Paragraph(f"Total detections: {len(ev)} | Alerts: {len(al)} | Summary: {json.dumps(s.summary or {})[:400]}", st["Normal"]), Spacer(1, 10)]
    cnt = Counter(e.label for e in ev); rows = [["Class", "Detections", "Avg confidence"]] + [[k, v, f"{sum(e.confidence for e in ev if e.label == k) / v:.2f}"] for k, v in cnt.most_common()]
    tb = Table(rows); tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey), ("GRID", (0, 0), (-1, -1), .3, colors.grey)])); el += [tb, Spacer(1, 10)]
    if al: el += [Paragraph("Alerts", st["Heading2"])] + [Paragraph(f"[{a.severity}] {a.message}", st["Normal"]) for a in al[:50]]
    doc.build(el); return buf.getvalue()
