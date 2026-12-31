"""Refresh map/unitstacks.txt and map/buildings.txt after the heightmap or provinces.bmp change.

Run from the mod root:  python ../_tools/heightmap/positions.py <warp.npz> [--write]
- height (4th column) = new heightmap grey / 10, never below the 9.5 water plane (how the existing files were made)
- a building outside its own state (column 1) moves to the nearest pixel inside it; naval markers follow the shore
  and floating harbors stay in adjacent sea provinces. Unit stacks are not moved: ships in port, movement and attack spots sit off their province
- victory point markers (unitstacks type 38) move to the real city (gcps_vp.json, located through the warp), or the
  nearest point inside the province when the real spot falls outside it
Existing markers keep their rotation. Without --write this only reports proposed changes.
"""
import glob, json, os, re, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from gcps import land_mask_and_ids

WATER_Y = 9.5


def pixel_sets(lab):
    """label -> (ys, xs) of its pixels, and of its interior (1 px in from the edge) when it has one."""
    order = np.argsort(lab, axis=None, kind="stable")
    flat = lab.ravel()[order]
    edge = np.zeros(lab.shape, bool)
    for ax in (0, 1):
        for s in (1, -1):
            edge |= np.roll(lab, s, ax) != lab
    inner = ~edge.ravel()[order]
    cuts = np.flatnonzero(np.diff(flat)) + 1
    out = {}
    for a, b in zip(np.r_[0, cuts], np.r_[cuts, len(flat)]):
        idx = order[a:b]
        keep = idx[inner[a:b]] if inner[a:b].any() else idx
        out[int(flat[a])] = np.divmod(keep, lab.shape[1])
    return out


def nearest_inside(sets, label, x, y):
    ys, xs = sets[label]
    k = np.argmin((ys - y) ** 2 + (xs - x) ** 2)
    return xs[k] + 0.5, ys[k] + 0.5


PER_COAST = ("naval_base_spawn", "coastal_bunker", "naval_headquarters", "naval_supply_hub")  # one per coastal province


def shorelines(ids, kinds):
    """Each coastal land province maps to (land x/y, sea ID, water x/y) edges."""
    h, w = ids.shape
    sea = np.isin(ids, [p for p, kind in kinds.items() if kind == "sea"])
    land = np.isin(ids, [p for p, kind in kinds.items() if kind == "land"])
    edges = {}
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        mask = land & np.roll(sea, (-dy, -dx), (0, 1))
        if dy:
            mask[-1 if dy == 1 else 0] = False  # only longitude wraps
        for y, x in zip(*np.nonzero(mask)):
            x, y = int(x), int(y)
            wx, wy = (x + dx) % w, y + dy
            edge = (x, y, int(ids[wy, wx]), wx, wy)
            edges.setdefault(int(ids[y, x]), []).append(edge)
    return edges


def naval_rebuild(lines, ids, kinds, st, height):
    """Keep one set of naval markers per coastal province, preserving valid exits.

    Land markers belong on the shore. Floating harbors instead name a land
    province in the final column and stand offshore in a bordering sea.
    """
    h, w = ids.shape
    shores = shorelines(ids, kinds)
    markers = PER_COAST + ("floating_harbor",)
    keep = {}
    output = list(lines)
    for n, line in enumerate(lines):
        fields = line.split(";")
        if len(fields) < 7 or fields[1] not in markers:
            continue
        output[n] = None
        typ = fields[1]
        x, y = int(float(fields[2])) % w, h - 1 - int(float(fields[4]))
        if not 0 <= y < h:
            continue
        at = int(ids[y, x])
        floating = typ == "floating_harbor"
        province = int(fields[6]) if floating else at
        if province not in shores or not st[province]:
            continue
        edges = shores[province]
        target = at if floating else int(fields[6])
        same_sea = [e for e in edges if e[2] == target]
        if floating and not same_sea:
            continue  # the replacement will use the port's exit
        if typ == "naval_base_spawn" and same_sea:
            edges = same_sea

        def distance(e):
            dx = abs(e[0] - x)
            return min(dx, w - dx) ** 2 + (e[1] - y) ** 2

        edge = min(edges, key=distance)
        wrong_exit = typ == "naval_base_spawn" and not same_sea
        rank = (wrong_exit, distance(edge))
        key = (province, typ)
        if key in keep and keep[key][0] <= rank:
            continue
        fields[0] = str(st[province])
        if not floating:
            if distance(edge):
                X, Z = edge[0] + .5, h - edge[1] - .5
                fields[2:5] = [f"{X:.2f}", f"{height(X, Z):.2f}", f"{Z:.2f}"]
            if typ == "naval_base_spawn":
                fields[6] = str(edge[2])
        keep[key] = (rank, n, ";".join(fields), edge)

    for _, n, line, _ in keep.values():
        output[n] = line
    added = 0
    for p, edges in sorted(shores.items()):
        if not st[p]:
            continue
        if (p, "naval_base_spawn") in keep:
            edge = keep[p, "naval_base_spawn"][3]
        else:
            best = np.argmax(np.bincount([e[2] for e in edges]))
            choices = [e for e in edges if e[2] == best]
            edge = choices[len(choices) // 2]
        x, y, sea, wx, wy = edge
        dx = (wx - x + w // 2) % w - w // 2
        rot = np.arctan2(y - wy, dx) + np.pi / 2
        for typ in markers:
            if (p, typ) in keep:
                continue
            floating = typ == "floating_harbor"
            X, Z = (wx + .5, h - wy - .5) if floating else (x + .5, h - y - .5)
            target = p if floating else sea if typ == "naval_base_spawn" else 0
            output.append(f"{st[p]};{typ};{X:.2f};{height(X, Z):.2f};{Z:.2f};{rot:.2f};{target}")
            added += 1
    print(f"  coastal provinces {len(shores)}, naval markers {len(keep) + added} ({added} added)")
    return [line for line in output if line is not None]



def main(warp_npz, write=False):
    ids, kinds = land_mask_and_ids()
    H, W = ids.shape
    hm = np.asarray(Image.open("map/heightmap.bmp")).astype(np.float32)
    st = np.zeros(ids.max() + 1, np.int32)
    for f in glob.glob("history/states/*.txt"):
        t = re.sub(r"#[^\n]*", "", open(f, encoding="utf-8", errors="ignore").read())
        m, pr = re.search(r"\bid\s*=\s*(\d+)", t), re.search(r"provinces\s*=\s*\{([^}]*)\}", t)
        if m and pr:
            st[[int(q) for q in pr.group(1).split() if q.isdigit() and int(q) < len(st)]] = int(m.group(1))
    states = st[ids]
    dry = np.where(hm >= WATER_Y * 10 + 1, states, 0)  # the engine wants buildings over land: province and heightmap
    prov_sets, state_sets = pixel_sets(ids), None

    # real city spot per VP province: lon/lat -> nearest map pixel through the warp
    w = np.load(warp_npz)
    lo, la = np.radians(w["lo"].ravel()), np.radians(w["la"].ravel())
    tree = cKDTree(np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)].astype(np.float32))
    del lo, la, w
    vp_target = {}
    for o in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gcps_vp.json"))):
        lo1, la1 = np.radians(o["lon"]), np.radians(o["lat"])
        _, i = tree.query([np.cos(la1) * np.cos(lo1), np.cos(la1) * np.sin(lo1), np.sin(la1)])
        pid = int(ids[int(o["y"]), int(o["x"]) % W])  # the province whose VP was matched
        vp_target[pid] = (i % W + 0.5, i // W + 0.5)
    del tree

    row = lambda z: min(H - 1, max(0, H - 1 - int(np.floor(z))))  # game z counts pixel rows from the bottom

    def height(x, z):
        return max(hm[row(z), int(x) % W] / 10.0, WATER_Y)

    for path, by_state in (("map/unitstacks.txt", False), ("map/buildings.txt", True)):
        if by_state and state_sets is None:
            state_sets = pixel_sets(dry)
        lines = open(path, encoding="utf-8").read().splitlines()
        if by_state:
            lines = naval_rebuild(lines, ids, kinds, st, height)
        moved = vp = dy = 0
        out = []
        for line in lines:
            p = line.split(";")
            if len(p) < 6:
                out.append(line)
                continue
            owner, x, z = int(p[0]), float(p[2]), float(p[4])
            if not by_state and p[1] == "38" and owner in vp_target:
                tx, ty = vp_target[owner]
                if ids[int(ty), int(tx) % W] != owner:
                    tx, ty = nearest_inside(prov_sets, owner, tx, ty)
                x, z = tx, H - ty
                vp += 1
            else:
                py, px = row(z), int(x) % W
                if by_state and p[1] not in PER_COAST + ("floating_harbor",) and dry[py, px] != owner and owner in state_sets:
                    nx, ny = nearest_inside(state_sets, owner, px, py)
                    x, z = nx, H - ny
                    moved += 1
            y = height(x, z)
            dy += abs(y - float(p[3])) > 0.05
            p[2], p[3], p[4] = f"{x:.2f}", f"{y:.2f}", f"{z:.2f}"
            out.append(";".join(p))
        print(f"{path}: {len(lines)} entries, height changed {dy}, moved back inside {moved}, victory points placed {vp}")
        if write:
            # no newline after the last entry (as vanilla): the engine reads a trailing one as an empty, invalid line
            open(path, "w", encoding="utf-8", newline="\r\n").write("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], "--write" in sys.argv[2:])
