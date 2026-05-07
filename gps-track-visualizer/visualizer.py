"""
GPS Track Visualizer
====================
A tool for visualizing GPS tracks on interactive maps.
Reads coordinate data from CSV files and generates visual analysis
including route maps, speed heatmaps, and accuracy indicators.

Author: Adil Nawaz Khan
"""

import pandas as pd
import folium
from folium.plugins import HeatMap, MiniMap
import argparse
import sys
from pathlib import Path


def load_track_data(filepath):
    """Load GPS track data from a CSV file.

    Expected columns: timestamp, latitude, longitude
    Optional columns: speed_kmh, accuracy_m, label

    Args:
        filepath: Path to the CSV file

    Returns:
        pandas DataFrame with parsed data
    """
    df = pd.read_csv(filepath, parse_dates=["timestamp"])

    # Validate required columns
    required = ["timestamp", "latitude", "longitude"]
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Sort by timestamp
    df = df.sort_values("timestamp").reset_index(drop=True)

    print(f"Loaded {len(df)} data points")
    print(f"Time range: {df['timestamp'].iloc[0]} to {df['timestamp'].iloc[-1]}")
    print(f"Bounding box: ({df['latitude'].min():.4f}, {df['longitude'].min():.4f}) "
          f"to ({df['latitude'].max():.4f}, {df['longitude'].max():.4f})")

    return df


def calculate_statistics(df):
    """Calculate summary statistics for the track.

    Args:
        df: DataFrame with track data

    Returns:
        Dictionary of statistics
    """
    stats = {
        "total_points": len(df),
        "duration": str(df["timestamp"].iloc[-1] - df["timestamp"].iloc[0]),
        "lat_range": (df["latitude"].min(), df["latitude"].max()),
        "lon_range": (df["longitude"].min(), df["longitude"].max()),
    }

    if "speed_kmh" in df.columns:
        stats["avg_speed"] = round(df["speed_kmh"].mean(), 1)
        stats["max_speed"] = round(df["speed_kmh"].max(), 1)

    if "accuracy_m" in df.columns:
        stats["avg_accuracy"] = round(df["accuracy_m"].mean(), 1)
        stats["max_accuracy"] = round(df["accuracy_m"].max(), 1)
        stats["poor_accuracy_count"] = int((df["accuracy_m"] > 5.0).sum())

    return stats


def get_accuracy_color(accuracy):
    """Return a color based on GPS accuracy value.

    Green = good accuracy, Yellow = moderate, Red = poor.

    Args:
        accuracy: Accuracy value in meters

    Returns:
        Hex color string
    """
    if accuracy <= 3.5:
        return "#27ae60"  # green - good
    elif accuracy <= 5.0:
        return "#f39c12"  # orange - moderate
    else:
        return "#e74c3c"  # red - poor


def create_map(df, stats):
    """Create an interactive map with the GPS track visualized.

    Features:
    - Track route drawn as a polyline
    - Color-coded markers based on GPS accuracy
    - Labeled landmarks
    - Speed heatmap layer
    - Minimap for orientation
    - Summary statistics popup

    Args:
        df: DataFrame with track data
        stats: Dictionary of calculated statistics

    Returns:
        folium.Map object
    """
    # Center map on the track's midpoint
    center_lat = df["latitude"].mean()
    center_lon = df["longitude"].mean()

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=14,
        tiles="OpenStreetMap",
    )

    # --- Layer 1: Route polyline ---
    coordinates = list(zip(df["latitude"], df["longitude"]))
    folium.PolyLine(
        coordinates,
        weight=3,
        color="#2c3e50",
        opacity=0.8,
        tooltip="GPS Track",
    ).add_to(m)

    # --- Layer 2: Data point markers ---
    has_accuracy = "accuracy_m" in df.columns

    for _, row in df.iterrows():
        # Determine marker color and size
        if has_accuracy:
            color = get_accuracy_color(row["accuracy_m"])
            radius = 5
        else:
            color = "#3498db"
            radius = 4

        # Build popup content
        popup_lines = [f"<b>Time:</b> {row['timestamp']}"]
        if "speed_kmh" in df.columns:
            popup_lines.append(f"<b>Speed:</b> {row['speed_kmh']} km/h")
        if has_accuracy:
            popup_lines.append(f"<b>Accuracy:</b> {row['accuracy_m']}m")
        popup_lines.append(f"<b>Lat:</b> {row['latitude']:.4f}")
        popup_lines.append(f"<b>Lon:</b> {row['longitude']:.4f}")

        popup_html = "<br>".join(popup_lines)

        # Use larger markers for labeled points (landmarks)
        if pd.notna(row.get("label", None)) and row["label"] != "":
            folium.Marker(
                location=[row["latitude"], row["longitude"]],
                popup=folium.Popup(
                    f"<b>{row['label']}</b><br>{popup_html}", max_width=250
                ),
                tooltip=row["label"],
                icon=folium.Icon(color="blue", icon="info-sign"),
            ).add_to(m)
        else:
            folium.CircleMarker(
                location=[row["latitude"], row["longitude"]],
                radius=radius,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.7,
                popup=folium.Popup(popup_html, max_width=250),
            ).add_to(m)

    # --- Layer 3: Speed heatmap (if speed data available) ---
    if "speed_kmh" in df.columns:
        heat_data = [
            [row["latitude"], row["longitude"], row["speed_kmh"]]
            for _, row in df.iterrows()
        ]
        HeatMap(
            heat_data,
            name="Speed Heatmap",
            min_opacity=0.3,
            radius=20,
            blur=15,
            show=False,  # hidden by default, toggle via layer control
        ).add_to(m)

    # --- Layer 4: Accuracy circles (if accuracy data available) ---
    if has_accuracy:
        accuracy_group = folium.FeatureGroup(name="Accuracy Circles", show=False)
        for _, row in df.iterrows():
            folium.Circle(
                location=[row["latitude"], row["longitude"]],
                radius=row["accuracy_m"],
                color=get_accuracy_color(row["accuracy_m"]),
                fill=True,
                fill_opacity=0.1,
                weight=1,
            ).add_to(accuracy_group)
        accuracy_group.add_to(m)

    # --- Legend ---
    if has_accuracy:
        legend_html = """
        <div style="position:fixed; bottom:30px; left:10px; z-index:1000;
                    background:white; padding:10px 14px; border-radius:8px;
                    box-shadow:0 2px 6px rgba(0,0,0,0.3); font-family:Arial;
                    font-size:12px; line-height:1.6;">
            <b>GPS Accuracy</b><br>
            <span style="color:#27ae60;">&#9679;</span> Good (&le; 3.5m)<br>
            <span style="color:#f39c12;">&#9679;</span> Moderate (3.5–5m)<br>
            <span style="color:#e74c3c;">&#9679;</span> Poor (&gt; 5m)
        </div>
        """
        m.get_root().html.add_child(folium.Element(legend_html))

    # --- Stats box ---
    stats_lines = [f"<b>GPS Track Summary</b>"]
    stats_lines.append(f"Points: {stats['total_points']}")
    stats_lines.append(f"Duration: {stats['duration']}")
    if "avg_speed" in stats:
        stats_lines.append(f"Avg Speed: {stats['avg_speed']} km/h")
        stats_lines.append(f"Max Speed: {stats['max_speed']} km/h")
    if "avg_accuracy" in stats:
        stats_lines.append(f"Avg Accuracy: {stats['avg_accuracy']}m")
        stats_lines.append(f"Poor readings: {stats['poor_accuracy_count']}")

    stats_html = f"""
    <div style="position:fixed; top:10px; right:10px; z-index:1000;
                background:white; padding:10px 14px; border-radius:8px;
                box-shadow:0 2px 6px rgba(0,0,0,0.3); font-family:Arial;
                font-size:12px; line-height:1.6;">
        {'<br>'.join(stats_lines)}
    </div>
    """
    m.get_root().html.add_child(folium.Element(stats_html))

    # --- Controls ---
    folium.LayerControl().add_to(m)
    MiniMap(toggle_display=True).add_to(m)

    return m


def main():
    parser = argparse.ArgumentParser(
        description="Visualize GPS tracks on interactive maps"
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="data/sample_track.csv",
        help="Path to CSV file with GPS data (default: data/sample_track.csv)",
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output HTML file path (default: output/<input_name>_map.html)",
    )

    args = parser.parse_args()

    # Check input file exists
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: File not found: {input_path}")
        sys.exit(1)

    # Set output path
    if args.output:
        output_path = Path(args.output)
    else:
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / f"{input_path.stem}_map.html"

    # Run the pipeline
    print(f"\n{'='*50}")
    print("GPS Track Visualizer")
    print(f"{'='*50}\n")

    print(f"Reading: {input_path}")
    df = load_track_data(input_path)

    print("\nCalculating statistics...")
    stats = calculate_statistics(df)

    print("\nGenerating map...")
    track_map = create_map(df, stats)

    print(f"Saving to: {output_path}")
    track_map.save(str(output_path))

    print(f"\nDone! Open {output_path} in your browser to view the map.")


if __name__ == "__main__":
    main()
