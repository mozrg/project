"""Emit ultra-compact Luau repair specs from Blender export *_manifest.json files."""

import json
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parent / "exports"


def to_lua_val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        esc = v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        return f'"{esc}"'
    if isinstance(v, list):
        return "{" + ",".join(to_lua_val(x) for x in v) + "}"
    if isinstance(v, dict):
        items = [f"{k}={to_lua_val(val)}" if k.isidentifier() else f"[{to_lua_val(k)}]={to_lua_val(val)}" for k, val in v.items()]
        return "{" + ",".join(items) + "}"
    return "nil"


def emit_spec(garage_id):
    m = json.loads((EXP_DIR / f"{garage_id}_manifest.json").read_text(encoding="utf-8"))
    ma = m["orientCheck"]["meshA"]
    mb = m["orientCheck"]["meshB"]
    pa = m["meshes"][ma]["positionStuds"]
    pb = m["meshes"][mb]["positionStuds"]
    compact_meshes = {}
    for k, info in m["meshes"].items():
        compact_meshes[k] = [info["rgb"][0], info["rgb"][1], info["rgb"][2], info["material"], info["transparency"], info["doubleSided"], info.get("hasTex", False)]
    spec = {
        "id": garage_id,
        "assetName": f"{garage_id}_Asset",
        "cx": m["worldCenterXZ"][0], "cz": m["worldCenterXZ"][1],
        "w": m["width"], "h": m["height"], "d": m["depth"],
        "expH": m["expectedHeightStuds"], "minY": m["minYStuds"],
        "meshA": ma, "meshB": mb,
        "posA": pa, "expDX": round(pb[0] - pa[0], 4), "expDZ": round(pb[2] - pa[2], 4),
        "meshes": compact_meshes,
        "shell": m["shell"], "lights": m["lights"], "signs": m["signs"], "markers": m["markers"],
    }
    return to_lua_val(spec)


if __name__ == "__main__":
    import sys
    for gid in sys.argv[1:]:
        out = Path(__file__).resolve().parent / f"{gid}_spec.lua.txt"
        out.write_text("return " + emit_spec(gid), encoding="utf-8")
        print(f"Wrote {out.name} ({out.stat().st_size} bytes)")
