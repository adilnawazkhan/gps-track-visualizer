# GPS Track Visualizer

A Python tool for visualizing GPS track data on interactive maps. Reads coordinate data from CSV files and generates rich visual analysis including route maps, speed heatmaps, and GPS accuracy indicators.

Built as a portfolio project exploring geospatial data visualization — relevant to positioning technology and test result analysis.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white)
![Folium](https://img.shields.io/badge/Folium-Maps-green)
![Pandas](https://img.shields.io/badge/Pandas-Data-orange)

## Features

- **Interactive route map** — GPS track plotted on OpenStreetMap with clickable data points
- **Accuracy color-coding** — Green/yellow/red markers based on GPS accuracy quality
- **Speed heatmap** — Toggle a heat layer showing speed variations along the route
- **Accuracy circles** — Visual representation of GPS uncertainty at each point
- **Landmark labels** — Named points of interest highlighted on the map
- **Summary statistics** — Total points, duration, average speed, and accuracy metrics
- **Minimap** — Small overview map for orientation

## Quick Start

```bash
# Clone the repository
git clone https://github.com/adilnawazkhan/gps-track-visualizer.git
cd gps-track-visualizer

# Install dependencies
pip install -r requirements.txt

# Run with sample data
python visualizer.py

# Run with your own data
python visualizer.py path/to/your/track.csv

# Specify output file
python visualizer.py data/sample_track.csv -o my_map.html
```

The output is an HTML file — open it in any browser to interact with the map.

## CSV Format

Your CSV file should have these columns:

| Column | Required | Description |
|--------|----------|-------------|
| `timestamp` | Yes | Date and time of the reading |
| `latitude` | Yes | Latitude coordinate |
| `longitude` | Yes | Longitude coordinate |
| `speed_kmh` | No | Speed in km/h |
| `accuracy_m` | No | GPS accuracy in meters |
| `label` | No | Name for the point (e.g., landmark) |

Example:
```csv
timestamp,latitude,longitude,speed_kmh,accuracy_m,label
2026-05-07 08:00:00,61.4978,23.7610,0.0,3.2,Tampere Railway Station
2026-05-07 08:01:30,61.4982,23.7625,12.5,4.1,
```

## Sample Output

The sample dataset traces a route through Tampere, Finland, passing landmarks like the Railway Station, Cathedral, Näsinneula Tower, and Pyynikki Observation Tower. The map includes:

- 24 GPS data points over ~35 minutes
- Speed variations from 0 to 16.8 km/h
- Accuracy readings from 3.1m to 7.1m
- 5 labeled landmarks

## Project Structure

```
gps-track-visualizer/
├── visualizer.py          # Main script
├── data/
│   └── sample_track.csv   # Sample GPS data (Tampere route)
├── requirements.txt
├── .gitignore
└── README.md
```

## Technologies

- **Python** — Core language
- **Pandas** — Data loading, cleaning, and analysis
- **Folium** — Interactive map generation with OpenStreetMap

## Why I Built This

As a student interested in positioning technologies and data visualization, I wanted to build a practical tool that combines both. This project mirrors real-world tasks in test result analysis — visualizing GPS tracks, detecting accuracy anomalies, and presenting data in an accessible way.

## License

MIT
