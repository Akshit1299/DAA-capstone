import random
import time
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sorting import merge_sort, insertion_sort, bubble_sort
from knapsack import knapsack_dp, knapsack_greedy
from graph import dijkstra, build_distance_matrix, nearest_neighbor, load_graph
from courier_planner import load_parcels, plan_trip

random.seed(1)
RUNS = 3


def timeit(func, *args):
    best = float("inf")
    for _ in range(RUNS):
        t = time.perf_counter()
        func(*args)
        best = min(best, time.perf_counter() - t)
    return best


def random_parcels(n):
    parcels = []
    for i in range(n):
        pr = random.randint(1, 5)
        parcels.append({"id": f"P{i}", "destination": random.randint(1, 50),
                        "weight": random.randint(1, 10), "priority": pr,
                        "deadline": random.randint(1, 48), "value": pr * 10})
    return parcels


def random_graph(n):
    g = {i: [] for i in range(n)}
    def add(a, b):
        w = random.randint(1, 20)
        g[a].append((b, w))
        g[b].append((a, w))
    for i in range(1, n):
        add(i, random.randint(0, i - 1))
    for _ in range(2 * n):
        a, b = random.randint(0, n - 1), random.randint(0, n - 1)
        if a != b:
            add(a, b)
    return g


results = {}


print("sorting...")
sizes = [100, 500, 1000, 2000, 4000]
res = {"bubble": [], "insertion": [], "merge": []}
for n in sizes:
    data = random_parcels(n)
    res["bubble"].append(timeit(bubble_sort, data))
    res["insertion"].append(timeit(insertion_sort, data))
    res["merge"].append(timeit(merge_sort, data))
    print("  n =", n, [round(res[k][-1], 4) for k in res])
results["sorting"] = {"sizes": sizes, **res}

plt.figure(figsize=(7, 4.5))
for name, label in [("bubble", "Bubble sort O(n^2)"), ("insertion", "Insertion sort O(n^2)"), ("merge", "Merge sort O(n log n)")]:
    plt.plot(sizes, res[name], marker="o", label=label)
plt.xlabel("Number of parcels")
plt.ylabel("Time (seconds)")
plt.title("Sorting runtime vs input size")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("charts/sorting_runtime.png", dpi=150)
plt.close()


print("knapsack...")
sizes_k = [50, 100, 200, 400, 800]
cap = 200
dp_t, gr_t, dp_v, gr_v = [], [], [], []
for n in sizes_k:
    data = random_parcels(n)
    dp_t.append(timeit(knapsack_dp, data, cap))
    gr_t.append(timeit(knapsack_greedy, data, cap))
    dp_v.append(knapsack_dp(data, cap)[0])
    gr_v.append(knapsack_greedy(data, cap)[0])
    print("  n =", n, round(dp_t[-1], 4), round(gr_t[-1], 5), dp_v[-1], gr_v[-1])
results["knapsack"] = {"sizes": sizes_k, "dp_time": dp_t, "greedy_time": gr_t, "dp_value": dp_v, "greedy_value": gr_v}


caps = [50, 100, 200, 400, 800]
data = random_parcels(300)
cap_t = [timeit(knapsack_dp, data, c) for c in caps]
results["knapsack_capacity"] = {"caps": caps, "time": cap_t}

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(sizes_k, dp_t, marker="o", label="DP  O(n*W)")
ax[0].plot(sizes_k, gr_t, marker="s", label="Greedy  O(n log n)")
ax[0].set_xlabel("Number of parcels (W = 200 kg)")
ax[0].set_ylabel("Time (seconds)")
ax[0].set_title("Knapsack runtime vs parcels")
ax[0].legend()
ax[0].grid(alpha=0.3)
ax[1].plot(caps, cap_t, marker="o", color="green")
ax[1].set_xlabel("Truck capacity W (300 parcels)")
ax[1].set_ylabel("Time (seconds)")
ax[1].set_title("DP runtime vs capacity")
ax[1].grid(alpha=0.3)
plt.tight_layout()
plt.savefig("charts/knapsack_runtime.png", dpi=150)
plt.close()


print("dijkstra...")
sizes_g = [100, 500, 1000, 2000, 5000]
dj_t = []
for n in sizes_g:
    g = random_graph(n)
    dj_t.append(timeit(dijkstra, g, 0))
    print("  nodes =", n, round(dj_t[-1], 5))
results["dijkstra"] = {"sizes": sizes_g, "time": dj_t}


print("tsp...")
stops_n = [10, 25, 50, 100, 200]
g = random_graph(500)
mat_t, nn_t = [], []
for k in stops_n:
    stops = [0] + random.sample(range(1, 500), k)
    mat_t.append(timeit(build_distance_matrix, g, stops))
    dm, _ = build_distance_matrix(g, stops)
    nn_t.append(timeit(nearest_neighbor, dm, 0, stops))
    print("  stops =", k, round(mat_t[-1], 4), round(nn_t[-1], 5))
results["tsp"] = {"stops": stops_n, "matrix_time": mat_t, "nn_time": nn_t}

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(sizes_g, dj_t, marker="o", color="purple")
ax[0].set_xlabel("Number of nodes (about 5 edges per node)")
ax[0].set_ylabel("Time (seconds)")
ax[0].set_title("Dijkstra (single source) runtime")
ax[0].grid(alpha=0.3)
ax[1].plot(stops_n, mat_t, marker="o", label="Dijkstra from every stop")
ax[1].plot(stops_n, nn_t, marker="s", label="Nearest neighbour")
ax[1].set_xlabel("Number of delivery stops (500 node graph)")
ax[1].set_ylabel("Time (seconds)")
ax[1].set_title("Route planning runtime")
ax[1].legend()
ax[1].grid(alpha=0.3)
plt.tight_layout()
plt.savefig("charts/graph_runtime.png", dpi=150)
plt.close()


print("full pipeline...")
caps_d = {"small": 22, "medium": 100, "large": 300}
steps = ["sorting", "knapsack", "dijkstra", "tsp"]
pipe = {}
for name in ["small", "medium", "large"]:
    parcels = load_parcels(f"data/parcels_{name}.csv")
    graph, nodes = load_graph(f"data/graph_{name}.json")
    best = {s: float("inf") for s in steps}
    for _ in range(5):
        r = plan_trip(parcels, graph, nodes, caps_d[name])
        for s in steps:
            best[s] = min(best[s], r["times"][s])
    pipe[name] = best
    print(" ", name, {k: round(v * 1000, 3) for k, v in best.items()})
results["pipeline"] = pipe

fig, ax = plt.subplots(figsize=(8, 4.5))
bottom = [0, 0, 0]
names = ["small", "medium", "large"]
for s in steps:
    vals = [pipe[n][s] * 1000 for n in names]
    ax.bar(names, vals, bottom=bottom, label=s)
    bottom = [bottom[i] + vals[i] for i in range(3)]
ax.set_ylabel("Time (milliseconds)")
ax.set_xlabel("Dataset")
ax.set_title("Time taken by each step of the planner")
ax.legend()
plt.tight_layout()
plt.savefig("charts/pipeline_breakdown.png", dpi=150)
plt.close()

with open("outputs/benchmark_results.json", "w") as f:
    json.dump(results, f, indent=1)

print("done, charts saved in charts/")
