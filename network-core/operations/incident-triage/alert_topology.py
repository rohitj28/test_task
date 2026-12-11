"""AI-assisted synthetic reference, Python 3.10+. Optional transitive topology."""
from alert_correlation import correlate

def expand_topology(dependencies):
    """Validate a directed acyclic dependency graph and return ancestor sets."""
    if not isinstance(dependencies, dict):
        raise ValueError("topology must be a dictionary")
    graph = {}
    for node, parents in dependencies.items():
        if not isinstance(node, str) or not node.strip() or not isinstance(parents, list):
            raise ValueError("invalid topology")
        if any(not isinstance(parent, str) or not parent.strip() for parent in parents):
            raise ValueError("invalid parent")
        graph[node] = set(parents)
    for parent in set().union(*graph.values()):
        graph.setdefault(parent, set())
    remaining = dict(graph)
    ancestors = {}
    while remaining:
        ready = [node for node, parents in remaining.items() if parents <= ancestors.keys()]
        if not ready:
            raise ValueError("circular dependency")
        for node in ready:
            parents = remaining.pop(node)
            ancestors[node] = sorted(parents.union(*(set(ancestors[p]) for p in parents)))
    return ancestors

def correlate_transitive(events, dependencies, window_seconds=300):
    """Candidate ancestors only; intermediate alerts are not required."""
    return correlate(events, expand_topology(dependencies), window_seconds)
