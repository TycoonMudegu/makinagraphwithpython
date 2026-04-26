import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator


OUTPUT_FOLDER = Path("generated_graphs")
OUTPUT_FOLDER.mkdir(exist_ok=True)

# Colours
AXIS_PINK = "#DE3163"
GRID_MAJOR = "#1FA83D"
GRID_MINOR = "#A7D7A7"
TEXT_COLOR = "black"
POINT_COLOR = "black"

# Fonts
AXIS_LABEL_FONT = "Times New Roman"
NUMBER_FONT = "Arial"
POINT_LABEL_FONT = "Arial"

AXIS_LABEL_SIZE = 7
NUMBER_SIZE = 9
POINT_LABEL_SIZE = 8
SERIES_LABEL_SIZE = 12
TITLE_SIZE = 12

# Line styles for multiple curves/lines
SERIES_STYLES = [
    {"color": "black", "linestyle": "-", "linewidth": 0.9},
    {"color": "#444444", "linestyle": "--", "linewidth": 0.9},
    {"color": "#222222", "linestyle": "-.", "linewidth": 0.9},
    {"color": "#666666", "linestyle": ":", "linewidth": 1.1},
]


def read_multiline_json():
    print("\nPaste the graph data below.")
    print("You may paste one graph JSON object, one extracted item, or the full graph-data pack.")
    print("When finished, type END on a new line.\n")

    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)

    raw_text = "\n".join(lines).strip()
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()

    if not raw_text:
        raise ValueError("No graph data was pasted.")

    return json.loads(raw_text)


def safe_filename(name):
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
    cleaned = "".join(ch if ch in allowed else "_" for ch in str(name))
    cleaned = cleaned.strip("_")
    return cleaned or "graph"


def get_next_filename(base_name="graph"):
    base_name = safe_filename(base_name)
    counter = 1

    while True:
        filename = OUTPUT_FOLDER / f"{base_name}{counter}.png"
        if not filename.exists():
            return filename
        counter += 1


def get_named_filename(base_name):
    base_name = safe_filename(base_name)
    filename = OUTPUT_FOLDER / f"{base_name}.png"

    if not filename.exists():
        return filename

    counter = 2
    while True:
        filename = OUTPUT_FOLDER / f"{base_name}_{counter}.png"
        if not filename.exists():
            return filename
        counter += 1


def format_number(n):
    n = float(n)
    return str(int(n)) if n.is_integer() else f"{n:g}"


def nice_step(span):
    """
    Chooses a readable tick step for both small and large graphs.
    """
    if span <= 10:
        return 1
    if span <= 20:
        return 2
    if span <= 60:
        return 5
    if span <= 120:
        return 10
    if span <= 300:
        return 20
    if span <= 800:
        return 100
    if span <= 2000:
        return 200
    if span <= 10000:
        return 1000
    return 5000


def adaptive_limits(values, include_zero=True):
    vmin = min(values)
    vmax = max(values)

    span = vmax - vmin
    if span == 0:
        span = 2

    pad = max(1, span * 0.20)

    lower = vmin - pad
    upper = vmax + pad

    if include_zero:
        if vmin >= 0:
            lower = 0
        else:
            lower = min(lower, 0)

        if vmax <= 0:
            upper = 0
        else:
            upper = max(upper, 0)

    lower = math.floor(lower)
    upper = math.ceil(upper)

    if lower == upper:
        upper += 1

    return lower, upper


def normalise_points(points):
    """
    Accepts:
    {"A": [1, 2], "B": [3, 4]}
    or
    [[1, 2], [3, 4]]
    """
    if isinstance(points, dict):
        return {
            str(label): (float(coords[0]), float(coords[1]))
            for label, coords in points.items()
        }

    if isinstance(points, list):
        return {
            f"P{i + 1}": (float(coords[0]), float(coords[1]))
            for i, coords in enumerate(points)
        }

    return {}


def collect_all_xy(spec):
    xs = []
    ys = []

    points = normalise_points(spec.get("points", {}))
    for x, y in points.values():
        xs.append(x)
        ys.append(y)

    for series in spec.get("series", []):
        series_points = normalise_points(series.get("points", []))
        for x, y in series_points.values():
            xs.append(x)
            ys.append(y)

    for guide in spec.get("guides", []):
        if "x" in guide and "y" in guide:
            xs.append(float(guide["x"]))
            ys.append(float(guide["y"]))

    return xs, ys


def get_limits(spec):
    if all(k in spec for k in ["x_min", "x_max", "y_min", "y_max"]):
        x_min = float(spec["x_min"])
        x_max = float(spec["x_max"])
        y_min = float(spec["y_min"])
        y_max = float(spec["y_max"])
        return x_min, x_max, y_min, y_max

    xs, ys = collect_all_xy(spec)

    if xs and ys:
        x_min, x_max = adaptive_limits(xs, include_zero=True)
        y_min, y_max = adaptive_limits(ys, include_zero=True)
        return x_min, x_max, y_min, y_max

    return -4, 4, -4, 4


def draw_double_arrow_axis(ax, start, end, axis="x", color=AXIS_PINK, linewidth=1.2):
    if axis == "x":
        ax.annotate(
            "",
            xy=(end, 0),
            xytext=(start, 0),
            arrowprops=dict(
                arrowstyle="<->",
                color=color,
                linewidth=linewidth,
                shrinkA=0,
                shrinkB=0,
                mutation_scale=12
            ),
            zorder=6
        )

    elif axis == "y":
        ax.annotate(
            "",
            xy=(0, end),
            xytext=(0, start),
            arrowprops=dict(
                arrowstyle="<->",
                color=color,
                linewidth=linewidth,
                shrinkA=0,
                shrinkB=0,
                mutation_scale=12
            ),
            zorder=6
        )


def draw_axis_numbers(ax, x_min, x_max, y_min, y_max, x_step, y_step):
    x_span = x_max - x_min
    y_span = y_max - y_min

    x_offset = 0.025 * y_span
    y_offset = 0.025 * x_span

    x_start = math.ceil(x_min / x_step) * x_step
    x_end = math.floor(x_max / x_step) * x_step

    y_start = math.ceil(y_min / y_step) * y_step
    y_end = math.floor(y_max / y_step) * y_step

    # x-axis numbers
    x = x_start
    while x <= x_end + 1e-9:
        if abs(x) < 1e-9:
            label = "0"
            ax.text(
                x - (0.015 * x_span),
                0 - x_offset,
                label,
                ha="right",
                va="top",
                fontsize=NUMBER_SIZE,
                fontname=NUMBER_FONT,
                color=TEXT_COLOR,
                zorder=7,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.05)
            )
        else:
            ax.text(
                x,
                0 - x_offset,
                format_number(x),
                ha="center",
                va="top",
                fontsize=NUMBER_SIZE,
                fontname=NUMBER_FONT,
                color=TEXT_COLOR,
                zorder=7,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.05)
            )
        x += x_step

    # y-axis numbers
    y = y_start
    while y <= y_end + 1e-9:
        if abs(y) >= 1e-9:
            ax.text(
                0 - y_offset,
                y,
                format_number(y),
                ha="right",
                va="center",
                fontsize=NUMBER_SIZE,
                fontname=NUMBER_FONT,
                color=TEXT_COLOR,
                zorder=7,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.05)
            )
        y += y_step


def draw_axis_labels(ax, x_min, x_max, y_min, y_max):
    x_span = x_max - x_min
    y_span = y_max - y_min

    ax.text(
        x_max - (0.06 * x_span),
        0 + (0.025 * y_span),
        "x",
        color=AXIS_PINK,
        fontsize=AXIS_LABEL_SIZE,
        fontname=AXIS_LABEL_FONT,
        fontstyle="italic",
        zorder=8,
        bbox=dict(facecolor="white", edgecolor="none", pad=0.02)
    )

    ax.text(
        0 + (0.025 * x_span),
        y_max - (0.06 * y_span),
        "y",
        color=AXIS_PINK,
        fontsize=AXIS_LABEL_SIZE,
        fontname=AXIS_LABEL_FONT,
        fontstyle="italic",
        zorder=8,
        bbox=dict(facecolor="white", edgecolor="none", pad=0.02)
    )


def draw_descriptive_axis_labels(ax, spec, x_min, x_max, y_min, y_max):
    """
    Optional labels like Quantity, Price, Time, Money.
    These are separate from x and y.
    """
    x_axis_label = spec.get("x_axis_label", "")
    y_axis_label = spec.get("y_axis_label", "")

    if x_axis_label:
        ax.text(
            (x_min + x_max) / 2,
            y_min - (0.07 * (y_max - y_min)),
            x_axis_label,
            ha="center",
            va="top",
            fontsize=8,
            fontname=NUMBER_FONT,
            color=TEXT_COLOR,
            zorder=8
        )

    if y_axis_label:
        ax.text(
            x_min - (0.08 * (x_max - x_min)),
            (y_min + y_max) / 2,
            y_axis_label,
            ha="center",
            va="center",
            rotation=90,
            fontsize=8,
            fontname=NUMBER_FONT,
            color=TEXT_COLOR,
            zorder=8
        )


def draw_guides(ax, guides):
    for guide in guides:
        if "x" not in guide or "y" not in guide:
            continue

        x = float(guide["x"])
        y = float(guide["y"])

        ax.plot(
            [x, x],
            [0, y],
            color="#555555",
            linestyle=":",
            linewidth=0.8,
            zorder=3
        )

        ax.plot(
            [0, x],
            [y, y],
            color="#555555",
            linestyle=":",
            linewidth=0.8,
            zorder=3
        )

        ax.plot(
            x,
            y,
            marker="o",
            markersize=3,
            color="#555555",
            zorder=5
        )


def draw_coordinate_shape(ax, spec):
    points = normalise_points(spec.get("points", {}))
    join_order = spec.get("join_order", [])

    show_coordinate_labels = spec.get("show_coordinate_labels", True)
    show_point_labels = spec.get("show_point_labels", True)

    # Join points
    if join_order and points:
        line_x = []
        line_y = []

        for label in join_order:
            label = str(label)
            if label in points:
                line_x.append(points[label][0])
                line_y.append(points[label][1])

        ax.plot(
            line_x,
            line_y,
            linewidth=0.9,
            color=POINT_COLOR,
            zorder=4
        )

    # Plot points
    for label, (x, y) in points.items():
        ax.plot(
            x,
            y,
            marker="o",
            markersize=3.5,
            color=POINT_COLOR,
            zorder=5
        )

        if show_coordinate_labels:
            label_text = f"{label}({format_number(x)}, {format_number(y)})"
        elif show_point_labels:
            label_text = label
        else:
            label_text = ""

        if label_text:
            ax.text(
                x + 0.10,
                y + 0.10,
                label_text,
                fontsize=POINT_LABEL_SIZE,
                fontname=POINT_LABEL_FONT,
                color=POINT_COLOR,
                zorder=6,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.06)
            )


def draw_multi_series(ax, spec):
    series_list = spec.get("series", [])

    for index, series in enumerate(series_list):
        style = SERIES_STYLES[index % len(SERIES_STYLES)]
        label = str(series.get("label", f"Line {index + 1}"))

        points = normalise_points(series.get("points", []))
        if not points:
            continue

        ordered_points = list(points.values())
        xs = [p[0] for p in ordered_points]
        ys = [p[1] for p in ordered_points]

        ax.plot(
            xs,
            ys,
            color=series.get("color", style["color"]),
            linestyle=series.get("linestyle", style["linestyle"]),
            linewidth=series.get("linewidth", style["linewidth"]),
            zorder=4
        )

        # point markers
        if series.get("show_markers", True):
            ax.plot(
                xs,
                ys,
                linestyle="",
                marker="o",
                markersize=3,
                color=series.get("color", style["color"]),
                zorder=5
            )

        # series label near last point
        if series.get("show_label", True):
            last_x = xs[-1]
            last_y = ys[-1]

            ax.text(
                last_x + 0.10,
                last_y + 0.10,
                label,
                fontsize=SERIES_LABEL_SIZE,
                fontname=POINT_LABEL_FONT,
                color=series.get("color", style["color"]),
                zorder=7,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.06)
            )


def draw_graph(spec, filename):
    # Allow extracted wrapper object from the graph pack
    if "graph_data" in spec and isinstance(spec["graph_data"], dict):
        graph_id = spec.get("id", "")
        inner = spec["graph_data"]
        if graph_id and "title" not in inner:
            inner["title"] = ""
        spec = inner

    x_min, x_max, y_min, y_max = get_limits(spec)

    if x_min >= x_max:
        raise ValueError("x_min must be less than x_max.")
    if y_min >= y_max:
        raise ValueError("y_min must be less than y_max.")

    x_span = x_max - x_min
    y_span = y_max - y_min

    x_step = float(spec.get("x_step", nice_step(x_span)))
    y_step = float(spec.get("y_step", nice_step(y_span)))

    subdivisions = int(spec.get("subdivisions_per_unit", 5))
    subdivisions = max(subdivisions, 1)

    minor_x_step = float(spec.get("x_minor_step", x_step / subdivisions))
    minor_y_step = float(spec.get("y_minor_step", y_step / subdivisions))

    fig, ax = plt.subplots(figsize=(8, 8), dpi=300)

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.set_aspect("equal", adjustable="box")
    ax.set_facecolor("white")

    for spine in ax.spines.values():
        spine.set_visible(False)

    ax.xaxis.set_major_locator(MultipleLocator(x_step))
    ax.yaxis.set_major_locator(MultipleLocator(y_step))
    ax.xaxis.set_minor_locator(MultipleLocator(minor_x_step))
    ax.yaxis.set_minor_locator(MultipleLocator(minor_y_step))

    ax.tick_params(
        axis="both",
        which="both",
        bottom=False,
        top=False,
        left=False,
        right=False,
        labelbottom=False,
        labelleft=False
    )

    # Grid
    ax.grid(which="major", color=GRID_MAJOR, linewidth=0.5, zorder=1)
    ax.grid(which="minor", color=GRID_MINOR, linewidth=0.18, zorder=1)

    # Axes
    if y_min <= 0 <= y_max:
        draw_double_arrow_axis(ax, x_min, x_max, axis="x", color=AXIS_PINK, linewidth=1.2)

    if x_min <= 0 <= x_max:
        draw_double_arrow_axis(ax, y_min, y_max, axis="y", color=AXIS_PINK, linewidth=1.2)

    draw_axis_numbers(ax, x_min, x_max, y_min, y_max, x_step, y_step)
    draw_axis_labels(ax, x_min, x_max, y_min, y_max)
    draw_descriptive_axis_labels(ax, spec, x_min, x_max, y_min, y_max)

    graph_type = spec.get("type", "coordinate_shape")

    if graph_type == "plain_plane":
        pass

    elif graph_type == "coordinate_shape":
        draw_coordinate_shape(ax, spec)

    elif graph_type == "multi_series":
        draw_multi_series(ax, spec)

    else:
        # fallback: draw points if present, series if present
        if "series" in spec:
            draw_multi_series(ax, spec)
        if "points" in spec:
            draw_coordinate_shape(ax, spec)

    if spec.get("guides"):
        draw_guides(ax, spec.get("guides", []))

    title = spec.get("title", "")
    if title:
        ax.set_title(
            title,
            fontsize=TITLE_SIZE,
            fontname=NUMBER_FONT,
            pad=10
        )

    plt.savefig(filename, dpi=1200, facecolor="white")
    plt.close()


def normalise_input(data):
    """
    Accepts:
    1. A single graph object
    2. A single extracted item with graph_data
    3. The full list from mathematics_topic1_graph_data_pack.json
    """
    if isinstance(data, list):
        output = []
        for item in data:
            if isinstance(item, dict) and item.get("graph_data"):
                output.append(item)
        return output

    if isinstance(data, dict):
        return [data]

    raise ValueError("Unsupported JSON input format.")


def main():
    print("Graph Wizard")
    print("This tool generates book-ready Cartesian graph PNGs.")

    while True:
        try:
            data = read_multiline_json()
            graph_items = normalise_input(data)

            saved_count = 0

            for item in graph_items:
                if "graph_data" in item:
                    graph_data = item.get("graph_data")
                    if not graph_data:
                        print(f"Skipped: {item.get('id', 'unnamed')} has no graph_data.")
                        continue

                    base_name = item.get("id", "graph")
                    filename = get_named_filename(base_name)
                    draw_graph(item, filename)
                    print(f"Saved: {filename}")
                    saved_count += 1

                else:
                    filename = get_next_filename("graph")
                    draw_graph(item, filename)
                    print(f"Saved: {filename}")
                    saved_count += 1

            print(f"\nDone. Generated {saved_count} graph(s).")

        except Exception as e:
            print(f"\nError: {e}")

        choice = input("\nGenerate another graph? Type Y to continue or N to exit: ").strip().lower()
        if choice not in ["y", "yes"]:
            print("Exited.")
            break


if __name__ == "__main__":
    main()