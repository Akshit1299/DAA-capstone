import heapq
import json
from itertools import permutations


def load_graph(filename):
    with open(filename) as f:
        data = json.load(f)

    nodes = {}
    for n in data["nodes"]:
        nodes[n["id"]] = n

    graph = {n: [] for n in nodes}
    for u, v, d in data["edges"]:
        graph[u].append((v, d))
        graph[v].append((u, d))

    return graph, nodes


def dijkstra(graph, source):
    dist = {n: float("inf") for n in graph}
    prev = {n: None for n in graph}
    dist[source] = 0

    pq = [(0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            new_d = d + w
            if new_d < dist[v]:
                dist[v] = new_d
                prev[v] = u
                heapq.heappush(pq, (new_d, v))

    return dist, prev


def get_path(prev, source, target):
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    if path[0] != source:
        return []
    return path


def build_distance_matrix(graph, stops):
    dist_matrix = {}
    paths = {}
    for s in stops:
        dist, prev = dijkstra(graph, s)
        dist_matrix[s] = {}
        for t in stops:
            dist_matrix[s][t] = dist[t]
            paths[(s, t)] = get_path(prev, s, t)
    return dist_matrix, paths


def nearest_neighbor(dist_matrix, start, stops):
    unvisited = set(stops)
    unvisited.discard(start)

    route = [start]
    current = start
    total = 0

    while unvisited:
        nxt = min(unvisited, key=lambda s: dist_matrix[current][s])
        total += dist_matrix[current][nxt]
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt

    total += dist_matrix[current][start]
    route.append(start)
    return route, total


def route_length(dist_matrix, route):
    total = 0
    for i in range(len(route) - 1):
        total += dist_matrix[route[i]][route[i + 1]]
    return total


def brute_force_tsp(dist_matrix, start, stops):
    others = [s for s in stops if s != start]
    best_route = None
    best_len = float("inf")
    for perm in permutations(others):
        r = [start] + list(perm) + [start]
        l = route_length(dist_matrix, r)
        if l < best_len:
            best_len = l
            best_route = r
    return best_route, best_len


def expand_route(paths, route):
    full = [route[0]]
    for i in range(len(route) - 1):
        seg = paths[(route[i], route[i + 1])]
        full.extend(seg[1:])
    return full
