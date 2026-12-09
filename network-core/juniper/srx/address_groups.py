"""AI-assisted synthetic reference; Python 3.10+, normalized IPv4 only."""
from ipaddress import IPv4Network, collapse_addresses

def expand(objects):
    """Resolve explicit @group references; reject invalid unused objects too."""
    if not isinstance(objects, dict) or not objects:
        raise ValueError("empty object inventory")
    cache = {}
    active = set()
    def visit(name):
        if name in active:
            raise ValueError(f"circular address reference: {name}")
        if name in cache:
            return cache[name]
        if name not in objects:
            raise ValueError(f"unknown address object: {name}")
        values = objects[name]
        if not isinstance(values, list) or not values:
            raise ValueError(f"invalid object: {name}")
        active.add(name)
        result = []
        for value in values:
            if not isinstance(value, str):
                raise ValueError("address entries must be strings")
            if value.startswith("@"):
                result.extend(visit(value[1:]))
            else:
                result.append(IPv4Network(value))
        active.remove(name)
        cache[name] = list(collapse_addresses(result))
        return cache[name]
    for name in objects:
        visit(name)
    return {name: [str(n) for n in cache[name]] for name in objects}
