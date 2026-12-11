"""AI-assisted synthetic reference, Python 3.10+. Optional transitive topology."""
from alert_correlation import correlate

def expand_topology(dependencies, *, max_nodes=1000, max_edges=10000, max_pairs=100000):
    """Validate a directed acyclic dependency graph and return ancestor sets."""
    if not isinstance(dependencies, dict):
        raise ValueError("topology must be a dictionary")
    if any(type(limit) is not int or limit < 0 for limit in (max_nodes, max_edges, max_pairs)):
        raise ValueError("invalid topology limit")
    if len(dependencies) > max_nodes:
        raise ValueError("topology node limit exceeded")
    graph = {}
    edge_count = 0
    for node, parents in dependencies.items():
        if not isinstance(node, str) or not node.strip() or not isinstance(parents, list):
            raise ValueError("invalid topology")
        if any(not isinstance(parent, str) or not parent.strip() for parent in parents):
            raise ValueError("invalid parent")
        edge_count += len(parents)
        if edge_count > max_edges:
            raise ValueError("topology edge limit exceeded")
        graph[node] = set(parents)
    for parent in set().union(*graph.values()):
        graph.setdefault(parent, set())
    if len(graph) > max_nodes:
        raise ValueError("topology node limit exceeded")
    remaining = dict(graph)
    pair_count = 0
    ancestors = {}
    while remaining:
        ready = [node for node, parents in remaining.items() if parents <= ancestors.keys()]
        if not ready:
            raise ValueError("circular dependency")
        for node in ready:
            parents = remaining.pop(node)
            expanded = set(parents)
            for parent in parents:
                expanded.update(ancestors[parent])
                if pair_count + len(expanded) > max_pairs:
                    raise ValueError("topology ancestor pair limit exceeded")
            pair_count += len(expanded)
            ancestors[node] = sorted(expanded)
    return ancestors

def correlate_transitive(events, dependencies, window_seconds=300):
    """Candidate ancestors only; intermediate alerts are not required."""
    return correlate(events, expand_topology(dependencies), window_seconds)
