"""Preference-based defeat and least-fixed-point grounded labelling."""


def grounded(nodes, defeats):
    labels = {node: "UNDEC" for node in sorted(set(nodes))}
    incoming = {node: set() for node in labels}
    for source, target in defeats:
        if source in labels and target in labels:
            incoming[target].add(source)
    changed = True
    while changed:
        changed = False
        for node in labels:
            if labels[node] != "UNDEC":
                continue
            attackers = incoming[node]
            if any(labels[a] == "IN" for a in attackers):
                labels[node] = "OUT"
                changed = True
            elif all(labels[a] == "OUT" for a in attackers):
                labels[node] = "IN"
                changed = True
    return labels


def framework(arguments):
    verified = {a["id"]: a for a in arguments if a["verified"]}
    defeats = []
    for a in verified.values():
        target = verified.get(a["conclusion"].get("attacks_argument_id"))
        if target and (a["strict"] or a["weight"] >= target["weight"]):
            defeats.append((a["id"], target["id"]))
    defeats.sort()
    return grounded(verified, defeats), defeats
