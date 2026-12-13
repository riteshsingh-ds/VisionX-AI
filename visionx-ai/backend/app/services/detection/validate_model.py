"""Run in a SEPARATE process with a timeout: loads weights and prints class names as JSON.
NOTE: .pt files are pickles and can execute code when loaded; this isolates the blast radius, it does not remove the risk."""
import json, sys
from ultralytics import YOLO
m = YOLO(sys.argv[1])
names = m.names
print(json.dumps({"names": [names[k] for k in sorted(names)], "task": getattr(m, "task", "")}))
