"""Thumbnails for the three research projects, drawn in the site's "night lab" style.

Each image is 1600x1000 (16:10, the card and detail-page crop), warm black ground, paper-coloured
line work and one amber accent, the same tokens as app/globals.css. No text: the card carries it.

  brain-mri-foundation-model  sagittal slice of the MNI ICBM 2009c average template drawn as isolines,
                              with a warped patch grid (tokens of a 3-D encoder, bent by a deformation field)
  gbd-epidemiology            dot-matrix world map (Natural Earth, Equal Earth projection), Korea in amber
  cardiac-output-ppg-ecg      schematic ECG and PPG traces on an ECG-paper grid, one pulse-transit interval marked

No participant data is used. The brain is a population-average template (152 adults); the waveforms
are synthetic shapes, not recordings.

Inputs (not in the repository):
  --mni-dir  folder holding mni_icbm152_{t1,gm,wm}_tal_nlin_sym_09a_converted.nii.gz. These ship inside the
             nilearn wheel (nilearn/datasets/data/). Template copyright (C) 1993-2009 Louis Collins,
             McConnell Brain Imaging Centre, Montreal Neurological Institute, McGill University.
  --world    Natural Earth admin-0 countries GeoJSON (public domain), e.g. ne_50m_admin_0_countries.geojson

Usage (from the repo root):
  python tools/figures/project_thumbnails.py --mni-dir <dir> --world <geojson>
Writes public/images/projects/<slug>/thumb.webp. Needs numpy, scipy, matplotlib, shapely, Pillow.
"""

from __future__ import annotations

import argparse
import gzip
import json
import struct
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.patches import Circle, PathPatch, Polygon  # noqa: E402
from scipy import ndimage  # noqa: E402

W, H = 1600, 1000
BG_TOP = np.array([0x18, 0x16, 0x14]) / 255
BG_BOTTOM = np.array([0x11, 0x10, 0x0E]) / 255
AMBER = np.array([0xE7, 0xA3, 0x5B]) / 255
PAPER = "#ebe5d9"
AMBER_HEX = "#e7a35b"
# Line widths are given in pixels of the 1600 px image and converted to points (dpi 100).
PX = 72 / 100


def canvas(glow_at, glow_radius=0.75, glow_alpha=0.10):
    """Figure with the site's card ground: vertical warm-black gradient plus one soft amber glow."""
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    yy, xx = np.mgrid[0:H, 0:W]
    t = (yy / (H - 1))[..., None]
    img = BG_TOP * (1 - t) + BG_BOTTOM * t
    gx, gy = glow_at
    d = np.hypot((xx - gx * W) / W, (yy - gy * H) / W) / glow_radius
    a = (glow_alpha * np.clip(1 - d, 0, 1) ** 2)[..., None]
    img = img * (1 - a) + AMBER * a
    ax.imshow(img, extent=(0, W, H, 0), interpolation="bilinear", zorder=0)
    return fig, ax


def grid(ax, step, alpha, lw=1.0, zorder=1):
    segs = [((x, 0), (x, H)) for x in range(0, W + 1, step)] + [((0, y), (W, y)) for y in range(0, H + 1, step)]
    ax.add_collection(LineCollection(segs, colors=[(0.92, 0.9, 0.85, alpha)], linewidths=lw * PX, zorder=zorder))


def save(fig, out):
    """Render to PNG in memory, store as WebP (next/image re-encodes for each card size anyway)."""
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    fig.savefig(buf, dpi=100, facecolor="#11100e", format="png")
    plt.close(fig)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.open(buf).convert("RGB").save(out, "WEBP", quality=90, method=6)
    print("wrote", out, out.stat().st_size // 1024, "KB")


# ---------------------------------------------------------------- brain


def read_nifti_u8(path):
    raw = gzip.open(path).read()
    dims = struct.unpack("<8h", raw[40:56])
    datatype = struct.unpack("<h", raw[70:72])[0]
    offset = int(struct.unpack("<f", raw[108:112])[0])
    assert datatype == 2, "expected uint8 template"
    nx, ny, nz = dims[1:4]
    return np.frombuffer(raw[offset : offset + nx * ny * nz], dtype=np.uint8).reshape((nx, ny, nz), order="F")


def template(mni_dir, kind):
    return read_nifti_u8(mni_dir / ("mni_icbm152_" + kind + "_tal_nlin_sym_09a_converted.nii.gz")).astype(float)


def brain(mni_dir, out):
    t1 = template(mni_dir, "t1")
    tissue_vol = (template(mni_dir, "gm") + template(mni_dir, "wm")) / 255
    i = 98 - 6  # x = -6 mm: just left of the midline (voxel i -> x = i - 98 mm)

    def sl(v):
        # Slice is (y, z). Anterior to the left, superior up.
        return np.flip(v[i].T, axis=(0, 1))

    up = 5
    T1 = ndimage.gaussian_filter(ndimage.zoom(sl(t1), up, order=3), 1.0 * up)
    tissue = ndimage.gaussian_filter(ndimage.zoom(sl(tissue_vol), up, order=1), 1.2 * up)
    mask = tissue > 0.28

    # Fit the brain's bounding box into the right part of the frame.
    rows, cols = np.nonzero(mask)
    r0, r1, c0, c1 = rows.min(), rows.max(), cols.min(), cols.max()
    box_h = 790
    s = box_h / (r1 - r0)
    cx = 840
    ox = cx - s * (c0 + c1) / 2
    oy = (H - box_h) / 2 - s * r0 + 10

    fig, ax = canvas(glow_at=(0.55, 0.42), glow_radius=0.62, glow_alpha=0.11)
    grid(ax, 80, 0.035)

    xs = ox + s * np.arange(T1.shape[1])
    ys = oy + s * np.arange(T1.shape[0])
    levels = np.percentile(T1[mask], np.linspace(14, 93, 9))
    inside = np.where(mask, T1, np.nan)
    ax.contour(xs, ys, inside, levels=levels, colors=PAPER, linewidths=1.8 * PX, alpha=0.44, zorder=3)
    outline = ax.contour(xs, ys, tissue, levels=[0.28], colors=PAPER, linewidths=2.8 * PX, alpha=0.88, zorder=4)

    # Clip path = the outer brain outline (largest closed contour).
    clip = max(outline.get_paths(), key=lambda p: len(p.vertices))
    clip_patch = PathPatch(clip, transform=ax.transData, facecolor="none", edgecolor="none")
    ax.add_patch(clip_patch)

    # Warped patch grid: a token grid bent by a smooth deformation field.
    cell = 64
    x_lo, x_hi = ox + s * c0 - cell, ox + s * c1 + cell
    y_lo, y_hi = oy + s * r0 - cell, oy + s * r1 + cell

    def warp(x, y):
        u = 13 * np.sin(2 * np.pi * (y - y_lo) / 520 + 0.6) * np.cos(2 * np.pi * (x - x_lo) / 700)
        v = 11 * np.sin(2 * np.pi * (x - x_lo) / 610 + 1.1) * np.cos(2 * np.pi * (y - y_lo) / 480)
        return x + u, y + v

    gx = np.arange(x_lo, x_hi + 1, cell)
    gy = np.arange(y_lo, y_hi + 1, cell)
    fine_y = np.linspace(y_lo, y_hi, 400)
    fine_x = np.linspace(x_lo, x_hi, 400)
    segs = [np.column_stack(warp(np.full_like(fine_y, x), fine_y)) for x in gx]
    segs += [np.column_stack(warp(fine_x, np.full_like(fine_x, y))) for y in gy]
    lc = LineCollection(segs, colors=[(*AMBER, 0.34)], linewidths=1.5 * PX, zorder=5)
    ax.add_collection(lc)
    lc.set_clip_path(clip_patch)

    # A few masked tokens, filled.
    rng = np.random.default_rng(7)
    cells = [(a, b) for a in range(len(gx) - 1) for b in range(len(gy) - 1)]
    for a, b in rng.permutation(cells)[:12]:
        n = 24
        e = np.linspace(0, 1, n)
        xs_ = np.concatenate([gx[a] + cell * e, np.full(n, gx[a + 1]), gx[a + 1] - cell * e, np.full(n, gx[a])])
        ys_ = np.concatenate([np.full(n, gy[b]), gy[b] + cell * e, np.full(n, gy[b + 1]), gy[b + 1] - cell * e])
        px, py = warp(xs_, ys_)
        poly = Polygon(np.column_stack([px, py]), closed=True, facecolor=(*AMBER, 0.2), edgecolor="none", zorder=4)
        ax.add_patch(poly)
        poly.set_clip_path(clip_patch)
    save(fig, out)


# ---------------------------------------------------------------- world


def equal_earth(lon, lat):
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    lam, phi = np.radians(lon), np.radians(lat)
    th = np.arcsin(np.sqrt(3) / 2 * np.sin(phi))
    x = 2 * np.sqrt(3) * lam * np.cos(th) / (3 * (9 * a4 * th**8 + 7 * a3 * th**6 + 3 * a2 * th**2 + a1))
    y = a4 * th**9 + a3 * th**7 + a2 * th**3 + a1 * th
    return x, y


def world(geojson, out):
    import shapely
    from shapely.geometry import shape

    feats = json.loads(geojson.read_text(encoding="utf-8"))["features"]
    land = shapely.union_all([shape(f["geometry"]) for f in feats if f["properties"].get("ADMIN") != "Antarctica"])
    shapely.prepare(land)
    step = 2.0
    lons = np.arange(-180 + step / 2, 180, step)
    lats = np.arange(-56, 82, step)
    LON, LAT = np.meshgrid(lons, lats)
    on = shapely.contains_xy(land, LON.ravel(), LAT.ravel())
    lon, lat = LON.ravel()[on], LAT.ravel()[on]

    ex, ey = equal_earth(lon, lat)
    bx, _ = equal_earth(np.array([180.0]), np.array([0.0]))
    scale = 1.1 * (W - 150) / (2 * bx[0])
    # Centre the land (not the globe) in the frame.
    cx = W / 2 - scale * (ex.min() + ex.max()) / 2
    cy = H / 2 + scale * (ey.min() + ey.max()) / 2
    X, Y = cx + scale * ex, cy - scale * ey

    korea = (126.98, 37.27)  # Suwon
    kx, ky = equal_earth(np.array([korea[0]]), np.array([korea[1]]))
    KX, KY = cx + scale * kx[0], cy - scale * ky[0]

    fig, ax = canvas(glow_at=(KX / W, KY / H), glow_radius=0.42, glow_alpha=0.13)
    # A few parallels, faint, across the whole frame (in Equal Earth a parallel is a straight line).
    for lat_line in range(-60, 90, 30):
        _, py = equal_earth(np.array([0.0]), np.array([float(lat_line)]))
        y = cy - scale * py[0]
        ax.plot([0, W], [y, y], color=PAPER, alpha=0.05, linewidth=1.2 * PX, zorder=1)

    dist = np.hypot(X - KX, Y - KY)
    colors = np.zeros((len(X), 4))
    colors[:, :3] = matplotlib.colors.to_rgb(PAPER)
    colors[:, 3] = 0.40 + 0.34 * np.clip(1 - dist / 560, 0, 1)
    ax.scatter(X, Y, s=(2.9 * 2 * PX) ** 2, c=colors, linewidths=0, zorder=2)

    for r, a in ((58, 0.25), (32, 0.55)):
        ax.add_patch(Circle((KX, KY), r, facecolor="none", edgecolor=(*AMBER, a), linewidth=1.6 * PX, zorder=3))
    ax.add_patch(Circle((KX, KY), 9.5, facecolor=AMBER_HEX, edgecolor="none", zorder=4))
    save(fig, out)


# ---------------------------------------------------------------- waveforms


def gauss(t, mu, sd):
    return np.exp(-0.5 * ((t - mu) / sd) ** 2)


def cardiac(out):
    rr = 0.86
    t = np.linspace(-0.55, 3.75, 6000)
    beats = np.arange(-1, 6) * rr
    ecg = np.zeros_like(t)
    ppg = np.zeros_like(t)
    ptt = 0.21
    for b in beats:
        tb = t - b
        ecg += 0.11 * gauss(tb, -0.19, 0.026) - 0.10 * gauss(tb, -0.028, 0.009) + 1.0 * gauss(tb, 0, 0.011)
        ecg += -0.24 * gauss(tb, 0.03, 0.012) + 0.28 * gauss(tb, 0.27, 0.052)
        tp = tb - ptt
        ppg += 1.0 * gauss(tp, 0.13, 0.062) * (tp > -0.2) + 0.42 * gauss(tp, 0.37, 0.085)
    ppg -= ppg.min()

    x = (t - t[0]) / (t[-1] - t[0]) * W
    ecg_y = 360 - 230 * ecg
    ppg_y = 815 - 250 * ppg / ppg.max()

    fig, ax = canvas(glow_at=(0.5, 0.72), glow_radius=0.65, glow_alpha=0.09)
    grid(ax, 25, 0.03)
    grid(ax, 125, 0.065)

    ax.fill_between(x, ppg_y, 815, color=AMBER_HEX, alpha=0.07, linewidth=0, zorder=2)
    ax.plot(x, ecg_y, color=PAPER, linewidth=2.8 * PX, alpha=0.92, solid_joinstyle="round", zorder=3)
    ax.plot(x, ppg_y, color=AMBER_HEX, linewidth=3.2 * PX, solid_joinstyle="round", zorder=3)

    # One pulse-transit interval: R peak (ECG) to the foot of the matching pulse (PPG).
    b = beats[2]
    xr = (b - t[0]) / (t[-1] - t[0]) * W
    tf = b + ptt - 0.02
    xf = (tf - t[0]) / (t[-1] - t[0]) * W
    yr = 360 - 230 * 1.0
    yf = float(np.interp(xf, x, ppg_y))
    dash = (0, (4, 5))
    ax.plot([xr, xr], [yr - 18, 880], color=PAPER, alpha=0.35, linewidth=1.4 * PX, linestyle=dash, zorder=2)
    ax.plot([xf, xf], [yf - 6, 880], color=PAPER, alpha=0.35, linewidth=1.4 * PX, linestyle=dash, zorder=2)
    ax.plot([xr, xf], [880, 880], color=AMBER_HEX, alpha=0.9, linewidth=2 * PX, zorder=3)
    for xx in (xr, xf):
        ax.plot([xx, xx], [870, 890], color=AMBER_HEX, alpha=0.9, linewidth=2 * PX, zorder=3)
    ax.add_patch(Circle((xr, yr), 6, facecolor=PAPER, edgecolor="none", zorder=4))
    ax.add_patch(Circle((xf, yf), 6, facecolor=AMBER_HEX, edgecolor="none", zorder=4))
    save(fig, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mni-dir", type=Path, required=True)
    ap.add_argument("--world", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[2] / "public/images/projects")
    args = ap.parse_args()
    brain(args.mni_dir, args.out / "brain-mri-foundation-model/thumb.webp")
    world(args.world, args.out / "gbd-epidemiology/thumb.webp")
    cardiac(args.out / "cardiac-output-ppg-ecg/thumb.webp")


if __name__ == "__main__":
    main()
