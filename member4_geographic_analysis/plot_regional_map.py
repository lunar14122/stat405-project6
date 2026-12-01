#!/usr/bin/env python3
"""Draw a slide-ready U.S. map from the project's real grouped flight counts.

Run: python member4_geographic_analysis/plot_regional_map.py
Uses the existing requirements.txt and bundled boundaries; no network is needed.
"""

import argparse
import hashlib
import json
from pathlib import Path

from analyze_geography import HERE, REGION_STATES, aggregate_rates, calculate_penalties, load_data
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as PlotPath
import numpy as np

ASSETS = HERE / "map_assets"
# Census state FIPS codes; 50 states plus DC, matching the source cleaning rules.
FIPS_TO_STATE = dict(pair.split() for pair in (
    "01 AL;02 AK;04 AZ;05 AR;06 CA;08 CO;09 CT;10 DE;11 DC;12 FL;13 GA;"
    "15 HI;16 ID;17 IL;18 IN;19 IA;20 KS;21 KY;22 LA;23 ME;24 MD;25 MA;"
    "26 MI;27 MN;28 MS;29 MO;30 MT;31 NE;32 NV;33 NH;34 NJ;35 NM;36 NY;"
    "37 NC;38 ND;39 OH;40 OK;41 OR;42 PA;44 RI;45 SC;46 SD;47 TN;48 TX;"
    "49 UT;50 VT;51 VA;53 WA;54 WV;55 WI;56 WY"
).split(";"))
STATE_TO_REGION = {state: region for region, states in REGION_STATES.items() for state in states.split()}


def decode_boundaries(path):
    """Decode delta-encoded TopoJSON, preserving multipolygons and interior rings."""
    topology = json.loads(path.read_text(encoding="utf-8"))
    scale = np.array(topology["transform"]["scale"])
    translate = np.array(topology["transform"]["translate"])
    arcs = [np.cumsum(a, axis=0) * scale + translate for a in topology["arcs"]]
    geometries = topology["objects"]["states"]["geometries"]
    ids = [g["id"].zfill(2) for g in geometries]
    if len(ids) != 51 or len(set(ids)) != 51 or set(ids) != set(FIPS_TO_STATE):
        raise ValueError("Expected exactly the 50 U.S. states and DC in the map.")
    if set(FIPS_TO_STATE.values()) != set(STATE_TO_REGION):
        raise ValueError("Map and upstream region lookup have different state coverage.")
    paths, owners = [], {}
    for geometry in geometries:
        state = FIPS_TO_STATE[geometry["id"].zfill(2)]
        region = STATE_TO_REGION[state]
        if geometry["type"] not in {"Polygon", "MultiPolygon"}:
            raise ValueError(f"Unsupported geometry: {geometry['type']}")
        polygons = [geometry["arcs"]] if geometry["type"] == "Polygon" else geometry["arcs"]
        for polygon in polygons:
            vertices, codes = [], []
            for ring in polygon:
                segments = []
                for i, arc_id in enumerate(ring):
                    owners.setdefault(abs(arc_id) if arc_id >= 0 else ~arc_id, set()).add(region)
                    segment = arcs[arc_id] if arc_id >= 0 else arcs[~arc_id][::-1]
                    segments.append(segment if i == 0 else segment[1:])
                points = np.concatenate(segments)
                if not np.allclose(points[0], points[-1]):
                    raise ValueError(f"Unclosed polygon ring for {state}.")
                # Simplification collapses some tiny islands into closed line segments.
                if len(points) < 4 or len(np.unique(points, axis=0)) < 3:
                    continue
                vertices.extend(points)
                codes.extend([PlotPath.MOVETO] + [PlotPath.LINETO] * (len(points) - 2) + [PlotPath.CLOSEPOLY])
            if vertices:
                paths.append((region, PlotPath(np.array(vertices), codes)))
    region_borders = [arcs[i] for i, regions in owners.items() if len(regions) > 1]
    return paths, region_borders


def main():
    preferred = HERE.parent / "member1_clean_data" / "summary-2022-2025.csv"
    default_input = preferred if preferred.exists() else HERE.parent / "summary-2022-2025.csv"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=default_input)
    parser.add_argument("--output-dir", type=Path, default=HERE / "plots")
    args = parser.parse_args()
    data = load_data(args.input)
    rates = calculate_penalties(aggregate_rates(data, ["Region"]), ["Region"]).set_index("Region")
    ranked = rates.sort_values("EveningPenaltyPP", ascending=False)
    topology_path = ASSETS / "states-albers-10m.json"
    paths, borders = decode_boundaries(topology_path)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12,
                         "text.color": "#1F3344", "svg.hashsalt": "stat405-region-map"})
    cmap = LinearSegmentedColormap.from_list("penalty", ["#F5F0E5", "#F2C178", "#D67239", "#9D3030"])
    max_penalty = float(ranked.EveningPenaltyPP.max())
    min_penalty = float(ranked.EveningPenaltyPP.min())
    # Include zero. The same data value receives exactly the same color everywhere.
    norm = Normalize(vmin=min(0, np.floor(min_penalty / 5) * 5),
                     vmax=max(25, np.ceil(max_penalty / 5) * 5))
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    fig.text(.045, .945, "The evening delay penalty varies across U.S. regions",
             fontsize=25, weight="bold", va="top")
    fig.text(.045, .885, f"2022–2025 BTS reporting flights  |  {int(data.TotalFlights.sum()):,} eligible flights  |  Unadjusted rates",
             fontsize=13, color="#586873")
    ax = fig.add_axes([.025, .225, .70, .625])
    for region, path in paths:
        ax.add_patch(PathPatch(path, facecolor=cmap(norm(rates.loc[region, "EveningPenaltyPP"])),
                               edgecolor="white", linewidth=.65, joinstyle="round"))
    for arc in borders:
        ax.plot(arc[:, 0], arc[:, 1], color="#61423D", linewidth=1.15, alpha=.8)
    ax.set(xlim=(-70, 980), ylim=(620, 0), aspect="equal")
    ax.axis("off")
    anchors = {"West": (225, 268), "Midwest": (557, 210),
               "South": (630, 395), "Northeast": (846, 179)}
    for region, anchor in anchors.items():
        value = rates.loc[region, "EveningPenaltyPP"]
        position = (840, 69) if region == "Northeast" else anchor
        ax.annotate(f"{region}\n+{value:.2f} pp", xy=anchor, xytext=position,
                    ha="center", va="center", fontsize=13, weight="bold",
                    bbox=dict(boxstyle="round,pad=.45", fc="white", ec="#D9D9D9", lw=.65, alpha=.96),
                    arrowprops=dict(arrowstyle="-", color="#586873", lw=1.15) if region == "Northeast" else None)
    ax.text(126, 615, "Alaska", fontsize=10, ha="center", color="#586873")
    ax.text(302, 615, "Hawaii", fontsize=10, ha="center", color="#586873")

    panel = fig.add_axes([.755, .26, .21, .56])
    panel.axis("off")
    panel.text(0, 1.02, "Morning → Evening", fontsize=14, weight="bold")
    for i, (region, row) in enumerate(ranked.iterrows()):
        y = .91 - i * .235
        color = cmap(norm(row.EveningPenaltyPP))
        panel.add_patch(Rectangle((0, y-.055), .018, .075, facecolor=color, transform=panel.transAxes))
        panel.text(.06, y, region, weight="bold", fontsize=14)
        panel.text(.06, y-.065, f"{row.MorningDelayRatePct:.2f}% → {row.EveningDelayRatePct:.2f}%",
                   fontsize=12, color="#586873")
        panel.text(.06, y-.135, f"+{row.EveningPenaltyPP:.2f} pp", fontsize=20, weight="bold", color=color)
    cax = fig.add_axes([.085, .187, .55, .022])
    colorbar = fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax,
                           orientation="horizontal", ticks=np.arange(norm.vmin, norm.vmax+1, 5))
    colorbar.outline.set_visible(False)
    colorbar.ax.tick_params(labelsize=10, length=0, pad=5)
    colorbar.set_label("Evening delay rate − morning delay rate (percentage points)", fontsize=11, labelpad=6)
    fig.text(.045, .087, "Regional estimates: each state shares its region’s value. Alaska and Hawaii are shown as insets and belong to West.",
             fontsize=10.5, color="#586873")
    fig.text(.045, .052, "Delay = departure 15+ minutes late. Scheduled local time: morning 06:00–11:59; evening 18:00–23:59. Cancelled flights excluded.",
             fontsize=10, color="#586873")
    fig.text(.045, .022, "Data: team BTS summary. Boundaries: U.S. Census Bureau (2017), via us-atlas 3.0.1. Colors show descriptive differences, not causal effects.",
             fontsize=9, color="#77838B")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for suffix in ("png", "svg"):
        path = args.output_dir / f"06_regional_evening_penalty_map.{suffix}"
        fig.savefig(path, dpi=240, facecolor="white", metadata={"Date": None} if suffix == "svg" else None)
        if suffix == "svg":
            path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n", encoding="utf-8")
        print(f"Saved {path}")
    plt.close(fig)
    # Retain the exact four values used to color the map, not 51 fabricated estimates.
    ranked.to_csv(args.output_dir / "06_regional_map_values.csv", float_format="%.10f")
    manifest = {"input_file": args.input.name,
                "input_sha256": hashlib.sha256(args.input.read_bytes()).hexdigest(),
                "boundaries_sha256": hashlib.sha256(topology_path.read_bytes()).hexdigest(),
                "geographies": "50 states + DC; colored by the four Census regions",
                "flight_total": int(data.TotalFlights.sum()), "measure": "EveningPenaltyPP",
                "aggregation": "100 * (sum(evening delayed)/sum(evening total) - sum(morning delayed)/sum(morning total))"}
    (args.output_dir / "06_regional_map_provenance.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print(ranked[["MorningDelayRatePct", "EveningDelayRatePct", "EveningPenaltyPP"]].round(2).to_string())


if __name__ == "__main__":
    main()
