import osmnx as ox
import networkx as nx
import random
import matplotlib.pyplot as plt
import argparse
import sys

def get_node_from_address(graph, address):
    """
    Geocodes an address string to (lat, lon) and finds the nearest graph node.
    """
    try:
        lat, lon = ox.geocode(address)
        # Find nearest node to these coordinates
        return ox.distance.nearest_nodes(graph, X=lon, Y=lat)
    except Exception as e:
        print(f"Error finding location '{address}': {e}")
        return None

def main():
    # Setup command line argument parsing
    parser = argparse.ArgumentParser(description="Calculate shortest driving route between two locations.")
    parser.add_argument("--start", type=str, help="Start location (e.g., 'Stanford University')")
    parser.add_argument("--end", type=str, help="End location (e.g., '1 Hacker Way, Menlo Park')")
    parser.add_argument("--place", type=str, default="Palo Alto, California, USA", help="City/Region to download")
    
    args = parser.parse_args()

    # 1. Load Graph Data
    print(f"Loading street network for {args.place}...")
    try:
        graph = ox.graph_from_place(args.place, network_type='drive')
    except Exception as e:
        print(f"Could not load map for {args.place}. Error: {e}")
        sys.exit(1)

    # 2. Pre-process Graph (Impute missing physics data)
    # Adds edge speeds and travel times based on road type if missing
    graph = ox.add_edge_speeds(graph)
    graph = ox.add_edge_travel_times(graph)

    # 3. Determine Start/End Nodes
    nodes = list(graph.nodes())
    start_node = None
    end_node = None

    # Handle Start Location
    if args.start:
        print(f"Geocoding start point: '{args.start}'...")
        start_node = get_node_from_address(graph, args.start)
    
    if start_node is None:
        if args.start: print("Could not find start address, defaulting to random.")
        start_node = random.choice(nodes)

    # Handle End Location
    if args.end:
        print(f"Geocoding destination: '{args.end}'...")
        end_node = get_node_from_address(graph, args.end)
    
    if end_node is None:
        if args.end: print("Could not find end address, defaulting to random.")
        end_node = random.choice(nodes)

    # Ensure start != end
    while start_node == end_node:
        end_node = random.choice(nodes)

    print(f"Routing from Node {start_node} -> Node {end_node}")

    # 4. Compute Shortest Path (Dijkstra's Algorithm)
    try:
        # Optimization metric: 'travel_time' (minimizes duration, not distance)
        route = nx.shortest_path(graph, start_node, end_node, weight='travel_time')
        
        # Calculate route statistics
        travel_time_seconds = nx.shortest_path_length(graph, start_node, end_node, weight='travel_time')
        travel_dist_meters = nx.shortest_path_length(graph, start_node, end_node, weight='length')
        
        print("-" * 30)
        print(f"Route Successfully Calculated")
        print(f"Distance: {travel_dist_meters / 1000:.2f} km")
        print(f"Est. Time: {travel_time_seconds / 60:.2f} min")
        print("-" * 30)

        # 5. Visualization
        output_filename = "maps/route_visualization.png"
        print(f"Generating visualization: {output_filename}")
        
        fig, ax = ox.plot_graph_route(
            graph, 
            route, 
            route_linewidth=4, 
            node_size=0, 
            bgcolor='#111111', # Dark mode background
            edge_color='#333333', # Faint street lines
            route_color='#00ffcc', # High contrast route color
            show=False, 
            close=False
        )
        plt.savefig(output_filename, dpi=300, bbox_inches='tight')
        print("Visualization saved.")

    except nx.NetworkXNoPath:
        print("Error: No path found between these locations (graph is likely disconnected).")

if __name__ == "__main__":
    main()