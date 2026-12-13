"""Safe extraction + validation of YOLO-format datasets."""
import zipfile
from pathlib import Path
import yaml

IMG = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

def safe_extract(zip_path: Path, dest: Path, max_bytes=2 * 1024**3, max_files=200_000):
    dest.mkdir(parents=True, exist_ok=True); root = dest.resolve(); total = 0
    with zipfile.ZipFile(zip_path) as z:
        infos = z.infolist()
        if len(infos) > max_files: raise ValueError("Too many files in archive")
        for i in infos:
            total += i.file_size
            if total > max_bytes: raise ValueError("Archive too large when extracted")
            if (i.external_attr >> 16) & 0o170000 == 0o120000: raise ValueError("Symlinks are not allowed")
            target = (dest / i.filename).resolve()
            if root != target and root not in target.parents: raise ValueError(f"Unsafe path in archive: {i.filename}")
        z.extractall(dest)

def _split_dir(base: Path, rel):
    rels = rel if isinstance(rel, list) else [rel]
    return [(base / r).resolve() for r in rels]

def validate(dest: Path) -> tuple[list[str], dict, Path | None]:
    errors: list[str] = []
    ys = sorted(dest.rglob("data.yaml")) or sorted(dest.rglob("*.yaml"))
    if not ys: return ["No data.yaml found"], {}, None
    yp = ys[0]
    try: cfg = yaml.safe_load(yp.read_text())
    except Exception as e: return [f"data.yaml is not valid YAML: {e}"], {}, None
    names = cfg.get("names")
    if isinstance(names, dict): names = [names[k] for k in sorted(names)]
    if not names or not isinstance(names, list): return ["data.yaml needs a non-empty 'names' list"], {}, yp
    base = (yp.parent / cfg["path"]).resolve() if cfg.get("path") else yp.parent
    info = {"nc": len(names), "names": names}
    for split in ("train", "val"):
        if split not in cfg: errors.append(f"data.yaml missing '{split}'"); continue
        imgs = []
        for d in _split_dir(base, cfg[split]):
            if base not in d.parents and d != base: errors.append(f"'{split}' path escapes dataset"); continue
            if not d.is_dir(): errors.append(f"{split} images folder not found: {d.name}"); continue
            imgs += [f for f in d.rglob("*") if f.suffix.lower() in IMG]
            lab_root = Path(str(d).replace("/images", "/labels"))
            for f in imgs:
                lf = Path(str(f).replace("/images/", "/labels/")).with_suffix(".txt")
                if not lf.exists(): continue  # background image: allowed
                for n, line in enumerate(lf.read_text().splitlines(), 1):
                    p = line.split()
                    if not p: continue
                    try:
                        ok = len(p) == 5 and 0 <= int(p[0]) < len(names) and all(0 <= float(v) <= 1 for v in p[1:])
                    except ValueError: ok = False
                    if not ok:
                        errors.append(f"Bad label in {lf.name}:{n} (need 'class x y w h', normalized, class < {len(names)})"); break
                if len(errors) > 10: break
        info[f"{split}_images"] = len(imgs)
        if not imgs: errors.append(f"No images in '{split}' split")
    if errors: return errors[:10], info, yp
    out = yp.parent / "data_abs.yaml"
    cfg["path"] = str(base); out.write_text(yaml.safe_dump(cfg))
    return [], info, out
