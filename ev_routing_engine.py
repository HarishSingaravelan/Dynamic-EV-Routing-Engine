import osmnx as ox
import networkx as nx
import random
import math
import matplotlib.pyplot as plt
import argparse
import sys

# ==========================================
# 1. HELPER FUNCTIONS
# ==========================================
def get_clean_speed_mph(speed_value):
    """
    Parses OSM maxspeed tags.
    Returns: integer speed in mph (default 25 if missing/bad)
    """
    if speed_value is None: return 25
    if isinstance(speed_value, list): speed_value = speed_value[0]
    speed_str = str(speed_value).lower().replace(' mph', '')
    try:
        return int(float(speed_str))
    except ValueError:
        return 25

def dist_heuristic(n1, n2, graph):
    """
    Heuristic for A* Algorithm: Euclidean distance between two nodes.
    Used to estimate remaining cost to target.
    """
    x1, y1 = graph.nodes[n1]['x'], graph.nodes[n1]['y']
    x2, y2 = graph.nodes[n2]['x'], graph.nodes[n2]['y']
    return math.sqrt((x1-x2)**2 + (y1-y2)**2)

def get_node_from_address(graph, address):
    """
    Geocodes an address string to (lat, lon) and finds the nearest graph node.
    """
    try:
        lat, lon = ox.geocode(address)
        return ox.distance.nearest_nodes(graph, X=lon, Y=lat)
    except Exception as e:
        print(f"Error finding location '{address}': {e}")
        return None

# ==========================================
# 2. MAIN EXECUTION
# ==========================================
def main():
    # Setup command line argument parsing
    parser = argparse.ArgumentParser(description="EV Multi-Objective Routing: Fastest vs. Eco-Friendly.")
    parser.add_argument("--start", type=str, help="Start address (e.g., 'Stanford University')")
    parser.add_argument("--end", type=str, help="End address (e.g., '1 Hacker Way, Menlo Park')")
    parser.add_argument("--place", type=str, default="Palo Alto, California, USA", help="City/Region to simulate")
    
    args = parser.parse_args()

    # --- LOAD MAP ---
    print(f"Loading street network for {args.place}...")
    try:
        graph = ox.graph_from_place(args.place, network_type='drive')
    except Exception as e:
        print(f"Could not load map for {args.place}. Error: {e}")
        sys.exit(1)

    # --- PHYSICS SIMULATION & DATA PREP ---
    print("Simulating stochastic traffic patterns and road elevation profiles...")
    
    # Physics Constants (Model: Standard Sedan EV)
    MASS_KG = 2000
    GRAVITY = 9.8
    FRICTION_COEFF = 0.015
    
    for u, v, data in graph.edges(data=True):
        # 1. Parse Speed
        raw_speed = data.get('maxspeed', 25)
        base_speed_mph = get_clean_speed_mph(raw_speed)
        
        # 2. Simulate Traffic (Stochastic Congestion)
        # 30% probability of congestion reducing speed by 50%
        congestion_factor = 0.5 if random.random() < 0.3 else 1.0
        real_speed_mph = base_speed_mph * congestion_factor
        
        speed_ms = real_speed_mph * 0.44704 # mph to m/s
        if speed_ms < 1: speed_ms = 1
        
        # 3. Simulate Elevation (Grade)
        # Random grade between -5% (downhill) and +5% (uphill)
        grade = random.uniform(-0.05, 0.05) 
        
        # 4. Energy Cost Function
        length_meters = data['length']
        
        friction_cost = length_meters * MASS_KG * GRAVITY * FRICTION_COEFF
        elevation_cost = length_meters * MASS_KG * GRAVITY * grade
        total_energy = friction_cost + elevation_cost
        
        # Regenerative Braking Efficiency (70% recovery on downhill)
        if total_energy < 0:
            total_energy *= 0.7 
            
        # Store Weights
        # A* requires non-negative weights, so we clamp min energy to 0.1
        data['energy_cost'] = max(total_energy, 0.1) 
        data['travel_time'] = length_meters / speed_ms

    # --- DETERMINE START/END NODES ---
    nodes = list(graph.nodes())
    start_node, end_node = None, None

    if args.start:
        print(f"Geocoding start: '{args.start}'...")
        start_node = get_node_from_address(graph, args.start)
    if args.end:
        print(f"Geocoding destination: '{args.end}'...")
        end_node = get_node_from_address(graph, args.end)
        
    # Fallbacks for missing/invalid addresses
    if start_node is None: start_node = random.choice(nodes)
    if end_node is None: end_node = random.choice(nodes)
    
    # Ensure start != end
    while start_node == end_node:
        end_node = random.choice(nodes)

    print(f"Routing from Node {start_node} -> Node {end_node}")

    # --- ALGORITHM EXECUTION ---
    try:
        # Route 1: Fastest (Dijkstra on 'travel_time')
        route_time = nx.shortest_path(graph, start_node, end_node, weight='travel_time')
        time_val = nx.shortest_path_length(graph, start_node, end_node, weight='travel_time')
        
        # Route 2: Eco-Friendly (A* on 'energy_cost')
        # We wrap the heuristic to pass the graph object
        route_energy = nx.astar_path(
            graph, 
            start_node, 
            end_node, 
            heuristic=lambda n1, n2: dist_heuristic(n1, n2, graph), 
            weight='energy_cost'
        )
        energy_val = nx.shortest_path_length(graph, start_node, end_node, weight='energy_cost')

        print("-" * 40)
        print(f"Fastest Route (Time Opt.): {time_val/60:.2f} min")
        print(f"Eco Route (Energy Opt.):   {energy_val/1000:.2f} kJ")
        print("-" * 40)

        # --- VISUALIZATION ---
        print("Generating Comparison Map...")
        fig, ax = ox.plot_graph_routes(
            graph, 
            [route_time, route_energy], 
            route_colors=['#00ccff', '#66ff66'], # Blue (Fast) vs Green (Eco)
            route_linewidths=4, 
            node_size=0,
            bgcolor='#111111', 
            edge_color='#333333',
            show=False, 
            close=False
        )
        
        plt.title("Routing Optimization: Fastest (Blue) vs. Eco-Friendly (Green)", color='white', fontsize=10)
        output_file = "maps/route_comparison.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"Visualization saved to {output_file}")

    except nx.NetworkXNoPath:
        print("Error: No path found between locations (graph disconnected).")
    except Exception as e:
        print(f"An error occurred during routing: {e}")

if __name__ == "__main__":
    main()