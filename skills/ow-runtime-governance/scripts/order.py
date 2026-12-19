"""Read one JSON trace and classify event pairs. Python 3.9+, standard library."""
import json
import sys
from collections import deque
from itertools import combinations


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def unique_object(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def path(graph, start, end):
    parent = {start: None}
    todo = deque([start])
    while todo:
        node = todo.popleft()
        if node == end:
            route = []
            while node is not None:
                route.append(node)
                node = parent[node]
            return route[::-1]
        for child in sorted(graph[node]):
            if child not in parent:
                parent[child] = node
                todo.append(child)
    return []


def check_acyclic(graph):
    degree = dict.fromkeys(graph, 0)
    for targets in graph.values():
        for target in targets:
            degree[target] += 1
    todo = [node for node in graph if not degree[node]]
    while todo:
        for target in graph[todo.pop()]:
            degree[target] -= 1
            if not degree[target]:
                todo.append(target)
    require(not any(degree.values()), "causal cycle")


def clock_edges(graph, clocks):
    """Add causal edges from standard vector clocks. Check claimed observations."""
    concurrent = set()
    for x, y in combinations(clocks, 2):
        a, vx = clocks[x]
        b, vy = clocks[y]
        require(vx.keys() == vy.keys(), "different vector domains")
        require(vx != vy, "identical clocks on distinct events")
        for src, dst, owner, v, w in [(x, y, a, vx, vy), (y, x, b, vy, vx)]:
            if w[owner] >= v[owner]:
                require(all(w[k] >= v[k] for k in v), "inconsistent vector clock")
                graph[src].add(dst)
        if vy[a] < vx[a] and vx[b] < vy[b]:
            concurrent.add(frozenset((x, y)))
    return concurrent


def analyze(trace):
    fields = {"events", "edges", "queries"}
    require(isinstance(trace, dict) and fields <= trace.keys() <= fields | {"clock_source"},
            "expected events, edges, queries and optional clock_source")
    require(all(isinstance(trace[k], list) for k in fields) and trace["events"]
            and trace["queries"], "supply arrays with events and queries")
    if "clock_source" in trace:
        require(label(trace["clock_source"]), "invalid vector source")
    graph, clocks = {}, {}
    for row in trace["events"]:
        keys = {"id", "kind", "actor", "scope"}
        require(isinstance(row, dict) and keys <= row.keys() <= keys | {"vector"}
                and all(label(row[k]) for k in keys), "invalid event")
        node, actor = row["id"], row["actor"]
        require(node not in graph, "duplicate event ID")
        graph[node] = set()
        if "vector" in row:
            v = row["vector"]
            require(label(trace.get("clock_source")), "missing vector source")
            require(isinstance(v, dict) and all(label(k) and type(n) is int and n >= 0
                    for k, n in v.items()) and v.get(actor, 0) > 0, "invalid vector")
            clocks[node] = actor, v

    for pair in trace["edges"] + trace["queries"]:
        require(isinstance(pair, list) and len(pair) == 2 and pair[0] != pair[1]
                and all(label(k) and k in graph for k in pair), "invalid event pair")
    for x, y in trace["edges"]:
        graph[x].add(y)
    concurrent = clock_edges(graph, clocks)
    check_acyclic(graph)
    for pair in concurrent:
        x, y = pair
        require(not path(graph, x, y) and not path(graph, y, x),
                "causal path contradicts vector clocks")

    rows = []
    for x, y in trace["queries"]:
        route = path(graph, x, y)
        if route:
            relation = "BEFORE"
        elif (route := path(graph, y, x)):
            relation = "AFTER"
        elif frozenset((x, y)) in concurrent:
            relation = "CONCURRENT"
        else:
            relation = "UNKNOWN"
        rows.append(dict(left=x, right=y, relation=relation, path=route))
    return {"comparisons": rows}


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "usage: python3 order.py trace.json")
        with open(sys.argv[1], encoding="utf-8") as source:
            result = analyze(json.load(source, object_pairs_hook=unique_object))
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, RecursionError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        sys.exit(2)
