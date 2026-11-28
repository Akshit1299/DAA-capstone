import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from courier_planner import load_parcels, plan_trip
from graph import load_graph, expand_route

ap = argparse.ArgumentParser()
ap.add_argument("--size", default="small")
args = ap.parse_args()

caps = {"small": 22, "medium": 100, "large": 300}
parcels = load_parcels(f"data/parcels_{args.size}.csv")
graph, nodes = load_graph(f"data/graph_{args.size}.json")
result = plan_trip(parcels, graph, nodes, caps[args.size])

plt.figure(figsize=(8, 7))


for u in graph:
    for v, d in graph[u]:
        if u < v:
            plt.plot([nodes[u]["x"], nodes[v]["x"]], [nodes[u]["y"], nodes[v]["y"]],
                     color="lightgrey", zorder=1)
            if args.size == "small":
                plt.text((nodes[u]["x"] + nodes[v]["x"]) / 2, (nodes[u]["y"] + nodes[v]["y"]) / 2,
                         str(d), fontsize=8, color="grey")


full = expand_route(result["paths"], result["route"])
for i in range(len(full) - 1):
    a, b = nodes[full[i]], nodes[full[i + 1]]
    plt.annotate("", xy=(b["x"], b["y"]), xytext=(a["x"], a["y"]),
                 arrowprops=dict(arrowstyle="->", color="red", lw=2), zorder=3)

stops = set(result["stops"])
for n in nodes.values():
    if n["id"] == 0:
        c = "green"
    elif n["id"] in stops:
        c = "orange"
    else:
        c = "lightblue"
    plt.scatter(n["x"], n["y"], s=250 if args.size == "small" else 60, color=c, edgecolor="black", zorder=4)
    if args.size == "small":
        plt.text(n["x"], n["y"], str(n["id"]), ha="center", va="center", fontsize=9, zorder=5)
        plt.text(n["x"], n["y"] - 5, n["name"], ha="center", fontsize=8)

plt.title(f"Delivery route ({args.size} dataset) - length {result['length']:.1f} km")
plt.xlabel("x")
plt.ylabel("y")
plt.text(1, 1, "green = depot, orange = delivery stop, blue = not visited", fontsize=8)
plt.tight_layout()
plt.savefig(f"charts/route_{args.size}.png", dpi=150)
print("saved charts/route_" + args.size + ".png")
