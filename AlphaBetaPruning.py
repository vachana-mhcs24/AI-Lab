import math

def alpha_beta(node, depth, alpha, beta, is_max, path, pruned, trace, name="Root"):
    """Returns (value, best_path). Records pruned branches in `pruned`."""
    indent = "    " * depth
    if not isinstance(node, list):
        trace.append(f"{indent}Leaf {name} = {node}")
        return node, [name]

    kind = "MAX" if is_max else "MIN"
    trace.append(f"{indent}{kind} {name}: enter  α={fmt(alpha)} β={fmt(beta)}")
    best = -math.inf if is_max else math.inf
    best_path = []

    for i, child in enumerate(node):
        child_name = f"{name}.{i}"
        val, child_path = alpha_beta(child, depth + 1, alpha, beta, not is_max,
                                     path, pruned, trace, child_name)
        if is_max:
            if val > best:
                best, best_path = val, child_path
            alpha = max(alpha, best)
        else:
            if val < best:
                best, best_path = val, child_path
            beta = min(beta, best)
        trace.append(f"{indent}{kind} {name}: got {val} from {child_name} -> "
                     f"best={best}  α={fmt(alpha)} β={fmt(beta)}")

        if alpha >= beta:                       # CUTOFF
            for j in range(i + 1, len(node)):
                cut = f"{name}.{j}"
                pruned.append((cut, leaves(node[j])))
                trace.append(f"{indent}  ✂ PRUNE {cut} (leaves {leaves(node[j])}) since α={fmt(alpha)} ≥ β={fmt(beta)}")
            break

    trace.append(f"{indent}{kind} {name}: return {best}")
    return best, [name] + best_path

def leaves(node):
    return [node] if not isinstance(node, list) else [x for c in node for x in leaves(c)]

def fmt(v):
    return "-∞" if v == -math.inf else "+∞" if v == math.inf else str(v)

def minimax(node, is_max):
    """Plain minimax, used only to verify alpha-beta gives the same answer."""
    if not isinstance(node, list):
        return node
    vals = [minimax(c, not is_max) for c in node]
    return max(vals) if is_max else min(vals)

def solve(tree, root_is_max=True, show_trace=True):
    pruned, trace = [], []
    value, path = alpha_beta(tree, 0, -math.inf, math.inf, root_is_max, [], pruned, trace)
    if show_trace:
        print("TRACE:")
        print("\n".join(trace))
    total = len(leaves(tree))
    cut = sum(len(l) for _, l in pruned)
    print(f"\nRoot value       : {value}")
    print(f"Best path        : {' -> '.join(path)}")
    print(f"Pruned branches  : {pruned if pruned else 'None'}")
    print(f"Leaves evaluated : {total - cut} / {total}")
    print(f"Minimax check    : {minimax(tree, root_is_max)}  "
          f"({'MATCH' if minimax(tree, root_is_max) == value else 'MISMATCH'})")
    return value

tree = [[[10, 9], [14, 18]], [[5, 4], [50, 3]]]

print("=" * 60)
print("MAIN PROBLEM (MAX root)")
print("=" * 60)
solve(tree)

def run_case(title, t, root_is_max=True):
    print("\n" + "=" * 60)
    print("EDGE CASE:", title)
    print("=" * 60)
    solve(t, root_is_max, show_trace=False)

run_case("Single leaf", 7)
run_case("All values equal", [[[5, 5], [5, 5]], [[5, 5], [5, 5]]])
run_case("Negative values", [[[-3, -8], [-1, -6]], [[-9, -2], [-4, -7]]])
run_case("Worst ordering (no pruning)", [[3, 4], [5, 6]])
run_case("Best ordering (max pruning)", [[6, 5], [4, 3]])
run_case("Unbalanced tree", [[3, [5, 1]], [2], [[8, 9], 0, 7]])
run_case("MIN at root", [[[10, 9], [14, 18]], [[5, 4], [50, 3]]], root_is_max=False)
run_case("3-way branching", [[3, 12, 8], [2, 4, 6], [14, 5, 2]]) 