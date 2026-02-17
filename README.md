# EV Route Optimizer & Traffic Simulation Engine

A multi-objective routing engine that calculates and compares **Fastest** (Time-Optimized) vs. **Eco-Friendly** (Energy-Optimized) paths for Electric Vehicles.

The system simulates real-world physics, including regenerative braking, aerodynamic drag, and road elevation to demonstrate how "shortest" is not always "most efficient."

---

## 📊 Algorithm Comparison

The following visualization demonstrates the trade-off between **Time** (Standard GPS) and **Energy** (Eco-Routing).

| **Baseline: Fastest Route** | **Efficient: Eco-Friendly Route** |
|:---:|:---:|
| <img src="maps/route_visualization.png" width="400"> | <img src="maps/route_comparison.png" width="400"> |
| **Algorithm:** Dijkstra | **Algorithm:** A* (A-Star) |
| **Metric:** Minimal Travel Time | **Metric:** Minimal Energy (kWh) |
| *Ignores elevation & drag* | *Accounts for drag, gravity & regen* |

> **Note:** The **Green Path** (Eco) may divert to flatter terrain or lower-speed roads to maximize regenerative braking and minimize aerodynamic drag, even if it adds slight travel time.

## How the Engines Work

### 1. `routing_engine.py` — The Baseline

This script establishes the foundational logic for geospatial routing. It is designed to be a lightweight, single-objective router.

- **Data Acquisition:** Uses `osmnx` to download a "driveable" street network graph from OpenStreetMap (OSM) for a specified city.
- **Graph Topology:** Converts the map into a mathematical graph where nodes are intersections and edges are roads.
- **Weighting:** Calculates `travel_time` for every edge based on speed limits and length.
- **Algorithm:** Utilizes **Dijkstra's Algorithm**, which explores the graph radially from the start node, guaranteeing the mathematically shortest path based on the single metric of time.
- **Output:** Generates a visual map showing the single fastest route.

---

### 2. `ev_routing_engine.py` — The Advanced Implementation

This script introduces multi-objective optimization and physics simulation to solve the "Fastest vs. Eco-friendly" trade-off.

- **Physics Engine:** Calculates the energy cost (Joules) for traversing an edge, considering:
  - **Rolling Resistance:** Friction of tires against the road.
  - **Aerodynamic Drag:** Energy loss increases quadratically with speed ($v^2$).
  - **Gravity & Grade:** Elevation changes are factored in, going uphill costs extra energy; going downhill uses negative energy (Regenerative Braking), capturing 70% of the potential energy.

- **Stochastic Simulation:** Simulates real-world messiness by randomly assigning "congestion" to 30% of roads, slowing them down and forcing the algorithms to adapt.

- **Dual Algorithms:**
  - **Dijkstra** is used for the **Fastest Route** (optimizing for time).
  - **A\* (A-Star)** is used for the **Eco-Route** (optimizing for energy). A* allows for a heuristic (Euclidean distance) to guide the search more efficiently toward the destination, crucial when weights like energy are complex and variable.

---

## 🚀 Features

- **Dual-Algorithm Routing:**
  - **Dijkstra's Algorithm:** Solves for the mathematically optimal travel *time*.
  - **A\* (A-Star) Search:** Solves for minimal *energy consumption* using custom heuristics.
- **Physics-Based Energy Model:**
  - Models **Regenerative Braking** (recovering energy on downhills).
  - Calculates **Aerodynamic Drag** (penalizing high-speed highways).
  - Accounts for **Rolling Resistance** and **Gravity/Grade**.
- **Stochastic Traffic Simulation:**
  - Randomly injects traffic congestion patterns to test algorithm robustness.
  - Parses and cleans messy OpenStreetMap data (handling invalid speed tags).
- **Geocoding:**
  - Converts natural language addresses (e.g., "Stanford University") into GPS coordinates automatically.

---

## 🛠️ Installation

**1. Clone the repository**

```bash
git clone https://github.com/HarishSingaravelan/Dynamic-EV-Routing-Engine
cd Dynamic-EV-Routing-Engine
```

**2. Install Dependencies**

It is recommended to use a virtual environment (Conda or venv).

```bash
pip install osmnx networkx matplotlib scipy
```

---

## 💻 Usage

### Basic Routing (Random Points)

Run the engine without arguments to generate routes between two random points in the default city (Palo Alto).

```bash
python ev_routing_engine.py
```

### Specific Locations

Route between specific landmarks or addresses.

```bash
python ev_routing_engine.py --start "Stanford Shopping Center" --end "Tesla HQ, Palo Alto"
```

### Change City

Explore routing in different cities.

```bash
python ev_routing_engine.py --place "San Francisco, California, USA" --start "Coit Tower" --end "Painted Ladies"
```

---

## 📊 How It Works

### The Physics Model

The engine calculates the energy cost ($E$) for every road segment using the following approximation:

$$E_{total} = E_{friction} + E_{drag} + E_{gravity}$$

- **Uphill:** $E_{gravity}$ is positive (consumes battery).
- **Downhill:** $E_{gravity}$ is negative. The engine captures 70% of this as Regenerative Braking.
- **High Speed:** $E_{drag}$ increases with the square of speed ($v^2$), making highways "expensive" for the Eco-Algorithm.

### The Algorithms

| Objective      | Algorithm        | Why?                                                                 |
|----------------|------------------|----------------------------------------------------------------------|
| Fastest Route  | Dijkstra         | Guarantees the absolute shortest travel time.                        |
| Eco Route      | A\* (A-Star)     | Efficiently finds the lowest energy path using Euclidean distance as a heuristic to guide the search. |

---

## 📂 Project Structure

- `ev_routing_engine.py` — The main application with physics simulation and dual routing.
- `routing_engine.py` — A baseline implementation using standard Dijkstra routing (useful for testing basic connectivity).
- `requirements.txt` — Python dependencies.

---

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

---
