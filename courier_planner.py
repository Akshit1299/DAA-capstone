import argparse
import csv
import time

from sorting import merge_sort
from knapsack import knapsack_dp, knapsack_greedy, print_table
from graph import (load_graph, build_distance_matrix, nearest_neighbor,
                   brute_force_tsp, expand_route)

SPEED = 30


def load_parcels(filename):
    parcels = []
    with open(filename) as f:
        for row in csv.DictReader(f):
            p = {
                "id": row["id"],
                "destination": int(row["destination"]),
                "weight": int(row["weight"]),
                "priority": int(row["priority"]),
                "deadline": int(row["deadline"]),
            }

            p["value"] = p["priority"] * 10
            parcels.append(p)
    return parcels


def show_parcels(parcels, title):
    print(title)
    print(f"  {'ID':<7}{'Dest':>5}{'Wt':>5}{'Pri':>5}{'Deadline':>10}{'Value':>7}")
    for p in parcels:
        print(f"  {p['id']:<7}{p['destination']:>5}{p['weight']:>5}"
              f"{p['priority']:>5}{p['deadline']:>10}{p['value']:>7}")


def plan_trip(parcels, graph, nodes, capacity, show_details=True):
    times = {}
    depot = 0

    t = time.perf_counter()
    sorted_parcels = merge_sort(parcels)
    times["sorting"] = time.perf_counter() - t

    t = time.perf_counter()
    best_value, chosen, table = knapsack_dp(sorted_parcels, capacity)
    times["knapsack"] = time.perf_counter() - t

    stops = [depot] + sorted(set(p["destination"] for p in chosen))

    t = time.perf_counter()
    dist_matrix, paths = build_distance_matrix(graph, stops)
    times["dijkstra"] = time.perf_counter() - t

    t = time.perf_counter()
    route, total = nearest_neighbor(dist_matrix, depot, stops)
    times["tsp"] = time.perf_counter() - t

    return {
        "sorted": sorted_parcels, "best_value": best_value, "chosen": chosen,
        "table": table, "stops": stops, "dist_matrix": dist_matrix,
        "paths": paths, "route": route, "length": total, "times": times,
    }


def check_deadlines(result, nodes):
    route = result["route"]
    dm = result["dist_matrix"]
    arrival = {}
    elapsed = 0
    for i in range(1, len(route) - 1):
        elapsed += dm[route[i - 1]][route[i]] / SPEED
        arrival[route[i]] = elapsed

    late = []
    for p in result["chosen"]:
        if arrival[p["destination"]] > p["deadline"]:
            late.append((p["id"], round(arrival[p["destination"]], 2), p["deadline"]))
    return arrival, late


def print_result(result, nodes, capacity, small):
    chosen = result["chosen"]
    total_wt = sum(p["weight"] for p in chosen)

    print("\n--- Phase 2: Packing plan ---")
    show_parcels(result["sorted"], "Parcels sorted by deadline (then priority):")

    if small:
        print()
        print_table(result["table"], result["sorted"], capacity)

    print(f"\nTruck capacity     : {capacity} kg")
    print(f"Parcels selected   : {len(chosen)}")
    print(f"Total weight loaded: {total_wt} kg")
    print(f"Total value (DP)   : {result['best_value']}")
    print("Selected parcels   :", ", ".join(p["id"] for p in chosen))

    greedy_val, _ = knapsack_greedy(result["sorted"], capacity)
    print(f"(greedy would give : {greedy_val})")

    print("\n--- Phase 3: Route ---")
    print("Stops to visit:", [nodes[s]["name"] for s in result["stops"] if s != 0])

    if small:
        print("\nShortest distances between stops (Dijkstra):")
        stops = result["stops"]
        print("      " + "".join(f"{s:>7}" for s in stops))
        for a in stops:
            print(f"{a:>5} " + "".join(f"{result['dist_matrix'][a][b]:>7.1f}" for b in stops))

    route = result["route"]
    print("\nDelivery order (nearest neighbour):")
    print("  " + " -> ".join(str(s) for s in route))
    if small:
        print("  " + " -> ".join(nodes[s]["name"] for s in route))
        print("Full road path:", " -> ".join(str(s) for s in expand_route(result["paths"], route)))
    print(f"Total route length: {result['length']:.1f} km")

    arrival, late = check_deadlines(result, nodes)
    print(f"Estimated driving time: {result['length'] / SPEED:.2f} hours (at {SPEED} km/h)")
    if late:
        print("Parcels that will miss their deadline:")
        for pid, eta, dl in late:
            print(f"   {pid}: arrives at {eta} h, deadline {dl} h")
    else:
        print("All selected parcels reach before their deadline.")

    if len(result["stops"]) <= 9:
        best_route, best_len = brute_force_tsp(result["dist_matrix"], 0, result["stops"])
        print(f"\nBrute force best route: {best_route}  length = {best_len:.1f} km")
        diff = (result["length"] - best_len) / best_len * 100
        print(f"Nearest neighbour is {diff:.1f}% longer than the best route")

    print("\n--- Time taken by each step ---")
    for name, tt in result["times"].items():
        print(f"  {name:<10}: {tt * 1000:.3f} ms")


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--size", default="small", choices=["small", "medium", "large"])
    ap.add_argument("--capacity", type=int, default=None, help="truck capacity in kg")
    ap.add_argument("--all-trips", action="store_true", help="keep planning trips until all parcels are gone")
    args = ap.parse_args()

    default_cap = {"small": 22, "medium": 100, "large": 300}
    capacity = args.capacity or default_cap[args.size]

    parcels = load_parcels(f"data/parcels_{args.size}.csv")
    graph, nodes = load_graph(f"data/graph_{args.size}.json")

    print("=" * 60)
    print(f"MINI-COURIER PLANNER   dataset: {args.size}")
    print("=" * 60)
    print(f"Parcels: {len(parcels)}   Graph nodes: {len(nodes)}   Capacity: {capacity} kg")

    small = args.size == "small"
    remaining = parcels
    trip = 1

    while remaining:
        print(f"\n######## TRIP {trip} ########")
        result = plan_trip(remaining, graph, nodes, capacity)
        if not result["chosen"]:
            print("No parcel fits in the truck. Stopping.")
            break
        print_result(result, nodes, capacity, small)

        if not args.all_trips:
            break

        done = set(p["id"] for p in result["chosen"])
        remaining = [p for p in remaining if p["id"] not in done]
        trip += 1
        print(f"\nParcels left for next trip: {len(remaining)}")


if __name__ == "__main__":
    main()
