# Indesign Graphs with Python

Generate clean, book-ready Cartesian graph images from JSON input using Python and Matplotlib.

## What This Project Does

`somegraphprojects.py` turns graph specifications into high-resolution PNG files in the `generated_graphs/` folder.

It supports:
- Coordinate-plane point plotting
- Connected coordinate shapes
- Multi-series line graphs
- Optional guides and custom axis labels
- Automatic bounds and tick-step handling when limits are not provided

## Project Structure

```text
.
|-- somegraphprojects.py
|-- generated_graphs/        # output images (ignored by git)
|-- .gitignore
`-- README.md
```

## Requirements

- Python 3.9+
- Matplotlib

Install dependencies:

```bash
pip install matplotlib
```

## Run

```bash
python somegraphprojects.py
```

The script prompts you to paste JSON. After pasting, type:

```text
END
```

to start generation.

## Input Formats

The script accepts:
- A single graph object
- A single extracted item containing `graph_data`
- A full list of graph-pack entries

Minimal single-graph example:

```json
{
  "type": "coordinate_shape",
  "title": "Simple Shape",
  "x_label": "x",
  "y_label": "y",
  "points": {
    "A": [0, 0],
    "B": [2, 3],
    "C": [4, 1]
  }
}
```

Multi-series example:

```json
{
  "type": "multi_series",
  "title": "Sales Comparison",
  "x_label": "Month",
  "y_label": "Units",
  "series": [
    {
      "label": "Team A",
      "points": [[1, 10], [2, 15], [3, 12]]
    },
    {
      "label": "Team B",
      "points": [[1, 8], [2, 13], [3, 17]]
    }
  ]
}
```

## Output

- Images are saved as `.png` files inside `generated_graphs/`.
- Files are auto-named to avoid overwriting existing images.
- Export is high-resolution and suitable for print workflows.

## Notes

- If explicit axis limits are not supplied, the script derives them from the data.
- If an input item has an `id`, it is used as the output file base name.
- The tool runs in a loop so you can generate multiple graphs in one session.
