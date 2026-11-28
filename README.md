# Mini-Courier Planner

Capstone assignment - Design & Analysis of Algorithms (ETCCDA302), K.R. Mangalam University.

A small Python program that takes a list of parcels and a city road graph and then
1. sorts the parcels by deadline / priority (merge sort),
2. picks the best set of parcels for one truck trip (0/1 knapsack, dynamic programming),
3. finds shortest paths between the delivery points (Dijkstra),
4. builds the delivery route (nearest neighbour TSP approximation),
5. measures the runtime of every step.

## Folder structure

```
courier_planner/
  courier_planner.py   main program (runs all the steps)
  sorting.py           merge sort (+ bubble and insertion sort for comparison)
  knapsack.py          0/1 knapsack DP (+ greedy for comparison)
  graph.py             graph loading, Dijkstra, nearest neighbour, brute force TSP
  generate_data.py     creates the datasets in data/
  benchmark.py         runtime tests, creates the charts
  plot_route.py        draws the route on the graph
  data/                parcels_*.csv and graph_*.json for small, medium, large
  charts/              runtime charts and route pictures
  outputs/             saved program output (execution traces)
```

## How to run

Needs Python 3.8+ and matplotlib (only for charts): `pip install matplotlib`

```
python generate_data.py              # (optional) data is already included
python courier_planner.py --size small
python courier_planner.py --size medium
python courier_planner.py --size large
python courier_planner.py --size medium --all-trips    # plan trips until no parcel is left
python courier_planner.py --size small --capacity 17   # change truck capacity
python benchmark.py                  # runtime charts
python plot_route.py --size small    # route picture
```

## Data format

parcels_*.csv : `id, destination, weight (kg), priority (1-5), deadline (hours)`
graph_*.json  : `nodes` (id, name, x, y) and `edges` as `[u, v, distance_km]`. Node 0 is always the depot. Roads are two way.

Knapsack value of a parcel = priority x 10.

## Complexity

| Part | Time | Space |
|------|------|-------|
| Merge sort | O(n log n) | O(n) |
| Knapsack DP | O(n x W) | O(n x W) |
| Dijkstra (heap) | O((V + E) log V) | O(V) |
| Distance matrix for k stops | k x Dijkstra | O(k^2) |
| Nearest neighbour | O(k^2) | O(k) |

## Known limitations
- Deadlines are only used for sorting, the route itself does not try to meet them (it only reports late parcels).
- Nearest neighbour can be quite far from the best route (about 19% in the small dataset).
- Knapsack weights must be integers.
