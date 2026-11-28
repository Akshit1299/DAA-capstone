import csv
import json
import math
import random


def write_parcels(filename, parcels):
    with open(filename, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "destination", "weight", "priority", "deadline"])
        w.writerows(parcels)


def write_graph(filename, nodes, edges):
    with open(filename, "w") as f:
        json.dump({"nodes": nodes, "edges": edges}, f, indent=1)


def make_small():
    nodes = [
        {"id": 0, "name": "Depot (Gurugram)", "x": 50, "y": 50},
        {"id": 1, "name": "Sector 14", "x": 20, "y": 70},
        {"id": 2, "name": "DLF Phase 3", "x": 75, "y": 80},
        {"id": 3, "name": "Sohna Road", "x": 55, "y": 15},
        {"id": 4, "name": "Golf Course Rd", "x": 92, "y": 55},
        {"id": 5, "name": "MG Road", "x": 35, "y": 35},
        {"id": 6, "name": "Udyog Vihar", "x": 85, "y": 25},
        {"id": 7, "name": "Sector 56", "x": 12, "y": 42},
    ]
    edges = [
        [0, 1, 6], [0, 2, 5], [0, 5, 4], [0, 4, 7], [0, 3, 8],
        [1, 5, 5], [1, 2, 9], [1, 7, 6], [2, 4, 4], [4, 6, 5],
        [3, 5, 4], [3, 6, 3], [5, 7, 3],
    ]

    parcels = [
        ["P01", 1, 5, 4, 4],
        ["P02", 2, 3, 5, 2],
        ["P03", 3, 8, 2, 8],
        ["P04", 4, 4, 3, 5],
        ["P05", 5, 2, 1, 9],
        ["P06", 6, 6, 5, 3],
        ["P07", 7, 7, 3, 6],
        ["P08", 2, 2, 2, 7],
        ["P09", 5, 5, 4, 4],
        ["P10", 1, 9, 1, 10],
        ["P11", 4, 3, 4, 3],
        ["P12", 7, 4, 2, 8],
    ]
    write_graph("data/graph_small.json", nodes, edges)
    write_parcels("data/parcels_small.csv", parcels)


def make_random(name, num_nodes, num_parcels, seed):
    random.seed(seed)

    nodes = [{"id": 0, "name": "Depot", "x": 50, "y": 50}]
    for i in range(1, num_nodes):
        nodes.append({"id": i, "name": "Customer " + str(i),
                      "x": random.randint(0, 100), "y": random.randint(0, 100)})

    def dist(a, b):
        d = math.hypot(nodes[a]["x"] - nodes[b]["x"], nodes[a]["y"] - nodes[b]["y"])
        return round(d, 1) + 0.1

    edge_set = set()

    order = list(range(num_nodes))
    random.shuffle(order)
    for i in range(len(order) - 1):
        a, b = order[i], order[i + 1]
        edge_set.add((min(a, b), max(a, b)))

    for a in range(num_nodes):
        others = sorted((b for b in range(num_nodes) if b != a), key=lambda b: dist(a, b))
        for b in others[:3]:
            edge_set.add((min(a, b), max(a, b)))

    edges = [[a, b, dist(a, b)] for a, b in sorted(edge_set)]

    parcels = []
    for i in range(1, num_parcels + 1):
        parcels.append([
            "P" + str(i).zfill(4),
            random.randint(1, num_nodes - 1),
            random.randint(1, 10),
            random.randint(1, 5),
            random.randint(1, 48),
        ])

    write_graph("data/graph_" + name + ".json", nodes, edges)
    write_parcels("data/parcels_" + name + ".csv", parcels)


if __name__ == "__main__":
    make_small()
    make_random("medium", 40, 100, seed=7)
    make_random("large", 200, 1000, seed=11)
    print("datasets created in data/")
