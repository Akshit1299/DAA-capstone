def knapsack_dp(parcels, capacity):
    n = len(parcels)

    table = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wt = parcels[i - 1]["weight"]
        val = parcels[i - 1]["value"]
        for w in range(capacity + 1):
            table[i][w] = table[i - 1][w]

            if wt <= w:
                take = table[i - 1][w - wt] + val
                if take > table[i][w]:
                    table[i][w] = take

    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if table[i][w] != table[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1]["weight"]
    chosen.reverse()

    return table[n][capacity], chosen, table


def knapsack_greedy(parcels, capacity):
    items = sorted(parcels, key=lambda p: p["value"] / p["weight"], reverse=True)
    total = 0
    used = 0
    chosen = []
    for p in items:
        if used + p["weight"] <= capacity:
            chosen.append(p)
            used += p["weight"]
            total += p["value"]
    return total, chosen


def print_table(table, parcels, capacity):
    print("DP table (rows = parcels considered, columns = capacity)")
    header = "      " + "".join(f"{w:>4}" for w in range(capacity + 1))
    print(header)
    for i, row in enumerate(table):
        name = "none" if i == 0 else parcels[i - 1]["id"]
        print(f"{name:>5} " + "".join(f"{v:>4}" for v in row))
