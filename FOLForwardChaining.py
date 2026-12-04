import re

def parse_atom(s):
    """'Sells(p, q, r)' -> ('Sells', ('p', 'q', 'r'))"""
    s = s.strip()
    m = re.fullmatch(r"(\w+)\s*\((.*)\)", s)
    if not m:
        raise ValueError(f"Bad atom: {s}")
    args = tuple(a.strip() for a in m.group(2).split(",")) if m.group(2).strip() else ()
    return (m.group(1), args)

def parse_rule(s):
    """'A(x) & B(x) => C(x)' -> ([A(x), B(x)], C(x))"""
    lhs, rhs = s.split("=>")
    premises = [parse_atom(p) for p in lhs.split("&")]
    return (premises, parse_atom(rhs))

def show(atom):
    return f"{atom[0]}({', '.join(atom[1])})"

def is_var(t):
    return isinstance(t, str) and t[0].islower()

def unify(x, y, theta):
    """Unify two terms / argument tuples. Returns substitution dict or None."""
    if theta is None:
        return None
    if x == y:
        return theta
    if is_var(x):
        return unify_var(x, y, theta)
    if is_var(y):
        return unify_var(y, x, theta)
    if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y):
        for a, b in zip(x, y):
            theta = unify(a, b, theta)
            if theta is None:
                return None
        return theta
    return None

def unify_var(v, x, theta):
    if v in theta:
        return unify(theta[v], x, theta)
    if is_var(x) and x in theta:
        return unify(v, theta[x], theta)
    new = dict(theta)
    new[v] = x
    return new

def subst(theta, atom):
    pred, args = atom
    out = []
    for a in args:
        while is_var(a) and a in theta:
            a = theta[a]
        out.append(a)
    return (pred, tuple(out))

def match_premises(premises, facts, theta):
    """Yield every substitution that makes ALL premises true facts."""
    if not premises:
        yield theta
        return
    first, rest = premises[0], premises[1:]
    for f in facts:
        if f[0] != first[0] or len(f[1]) != len(first[1]):
            continue
        t = unify(first[1], f[1], dict(theta))
        if t is not None:
            yield from match_premises(rest, facts, t)

def forward_chain(facts, rules, query, verbose=True):
    facts = set(facts)
    if verbose:
        print("Initial facts:")
        for f in sorted(facts):
            print("   ", show(f))

    for f in facts:
        t = unify(query[1], f[1], {}) if f[0] == query[0] else None
        if t is not None:
            if verbose:
                print(f"\nQuery {show(query)} is already a fact. {t if t else ''}")
            return True, t

    iteration = 0
    while True:
        iteration += 1
        new = set()
        if verbose:
            print(f"\n--- Iteration {iteration} ---")
        for i, (premises, concl) in enumerate(rules, 1):
            for theta in match_premises(premises, facts, {}):
                q = subst(theta, concl)
                if q not in facts and q not in new:
                    new.add(q)
                    if verbose:
                        used = " & ".join(show(subst(theta, p)) for p in premises)
                        print(f"Rule {i}: {used}  =>  {show(q)}   theta={theta}")
                    t = unify(query[1], q[1], {}) if q[0] == query[0] else None
                    if t is not None:
                        if verbose:
                            print(f"\nGOAL REACHED: {show(q)}  (query {show(query)}, binding {t})")
                        return True, t
        if not new:
            if verbose:
                print("No new facts can be inferred.")
                print(f"\nQuery {show(query)} CANNOT be proved.")
            return False, None
        facts |= new


facts_txt = [
    "American(Robert)",
    "Enemy(A, America)",
    "Owns(A, T1)",           
    "Missile(T1)",
]
rules_txt = [
    "American(p) & Weapon(q) & Sells(p, q, r) & Hostile(r) => Criminal(p)",
    "Missile(x) & Owns(A, x) => Sells(Robert, x, A)",
    "Missile(x) => Weapon(x)",
    "Enemy(x, America) => Hostile(x)",
]

facts = [parse_atom(f) for f in facts_txt]
rules = [parse_rule(r) for r in rules_txt]

print("=" * 60)
print("MAIN PROBLEM: Prove Criminal(Robert)")
print("=" * 60)
forward_chain(facts, rules, parse_atom("Criminal(Robert)"))

def run_case(title, f_txt, r_txt, q_txt):
    print("\n" + "=" * 60)
    print("EDGE CASE:", title)
    print("=" * 60)
    ok, theta = forward_chain([parse_atom(f) for f in f_txt],
                              [parse_rule(r) for r in r_txt],
                              parse_atom(q_txt))
    print("RESULT:", "PROVED" if ok else "NOT PROVED", theta if theta else "")

run_case("Query already in KB", facts_txt, rules_txt, "American(Robert)")

run_case("Missing fact (no Enemy)", facts_txt[:1] + facts_txt[2:], rules_txt, "Criminal(Robert)")

run_case("Variable query Criminal(z)", facts_txt, rules_txt, "Criminal(z)")

run_case("Empty KB", [], rules_txt, "Criminal(Robert)")

run_case("Person not in KB", facts_txt, rules_txt, "Criminal(John)")