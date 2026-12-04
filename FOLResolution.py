import re, itertools

def parse_lit(s):
    s = s.strip()
    neg = False
    while s.startswith("~"):
        neg, s = not neg, s[1:].strip()
    m = re.fullmatch(r"(\w+)\s*\((.*)\)", s)
    if not m:
        raise ValueError(f"Bad literal: {s}")
    args = tuple(a.strip() for a in m.group(2).split(","))
    return (neg, m.group(1), args)

def show_lit(l):
    return ("¬" if l[0] else "") + f"{l[1]}({', '.join(l[2])})"

def show_clause(c):
    return "{ }  (EMPTY)" if not c else " ∨ ".join(show_lit(l) for l in sorted(c, key=str))

def negate(l):
    return (not l[0], l[1], l[2])

def to_cnf(sentence, verbose=True):
    """Returns list of clauses (each clause = frozenset of literals)."""
    s = sentence.strip()
    if "=>" in s:
        lhs, rhs = s.split("=>")
        prem = [parse_lit(p) for p in lhs.split("&")]
        concl = [parse_lit(c) for c in rhs.split("&")]
        # Eliminate implication: A & B => C   ==  ~(A & B) | C
        # Move negation inward:  ~(A & B)     ==  ~A | ~B   (De Morgan, ~~X = X)
        neg_prem = [negate(p) for p in prem]
        # If conclusion has &, distribute: (~A|~B|C1) & (~A|~B|C2)
        clauses = [frozenset(neg_prem + [c]) for c in concl]
        if verbose:
            print(f"   {s}")
            print(f"     -> eliminate =>  : ¬({' ∧ '.join(show_lit(p) for p in prem)}) ∨ "
                  f"{' ∧ '.join(show_lit(c) for c in concl)}")
            for c in clauses:
                print(f"     -> CNF clause    : {show_clause(c)}")
        return clauses
    if "&" in s:   # conjunction of facts -> split
        clauses = [frozenset([parse_lit(p)]) for p in s.split("&")]
        if verbose:
            print(f"   {s}\n     -> split ∧      : " + " , ".join(show_clause(c) for c in clauses))
        return clauses
    clause = frozenset(parse_lit(p) for p in s.split("|"))
    if verbose:
        print(f"   {s}\n     -> clause        : {show_clause(clause)}")
    return [clause]

def is_var(t):
    return t[0].islower()

def walk(t, theta):
    while is_var(t) and t in theta:
        t = theta[t]
    return t

def unify_args(xs, ys, theta):
    if len(xs) != len(ys):
        return None
    theta = dict(theta)
    for x, y in zip(xs, ys):
        x, y = walk(x, theta), walk(y, theta)
        if x == y:
            continue
        if is_var(x):
            theta[x] = y
        elif is_var(y):
            theta[y] = x
        else:
            return None          # two different constants
    return theta

def subst_lit(theta, l):
    return (l[0], l[1], tuple(walk(a, theta) for a in l[2]))

counter = itertools.count(1)
def rename(clause):
    """Give every variable in the clause a fresh name (x -> x_7)."""
    n = next(counter)
    mp = {}
    out = []
    for neg, p, args in clause:
        new_args = []
        for a in args:
            if is_var(a):
                mp.setdefault(a, f"{a.split('_')[0]}_{n}")
                a = mp[a]
            new_args.append(a)
        out.append((neg, p, tuple(new_args)))
    return frozenset(out)

def clean_names(clause):
    """Pretty print: x_7 -> x (only for display)."""
    return frozenset((n, p, tuple(a.split("_")[0] if is_var(a) else a for a in args))
                     for n, p, args in clause)

def resolve(c1, c2):
    """Return list of (resolvent, theta, lit1, lit2)."""
    c2 = rename(c2)
    results = []
    for l1 in c1:
        for l2 in c2:
            if l1[1] == l2[1] and l1[0] != l2[0]:
                theta = unify_args(l1[2], l2[2], {})
                if theta is not None:
                    rest = [subst_lit(theta, l) for l in (c1 - {l1}) | (c2 - {l2})]
                    results.append((frozenset(rest), theta, l1, l2))
    return results

def is_tautology(c):
    return any(negate(l) in c for l in c)

def canon(c):
    """Canonical form ignoring variable names (to detect duplicates)."""
    return frozenset((n, p, tuple("?" if is_var(a) else a for a in args)) for n, p, args in c)

def resolution_prove(kb_sentences, query, max_steps=2000, verbose=True):
    if verbose:
        print("STEP 1: Convert KB to CNF")
    kb = []
    for s in kb_sentences:
        kb.extend(to_cnf(s, verbose))

    goal = parse_lit(query)
    neg_goal = frozenset([negate(goal)])
    if verbose:
        print("\nSTEP 2: Final clause list")
        for i, c in enumerate(kb, 1):
            print(f"   C{i}: {show_clause(c)}")
        print(f"\nSTEP 3: Negate the goal  ->  {show_clause(neg_goal)}")
        print("\nSTEP 4: Resolve (set-of-support, BFS) until EMPTY clause\n")

    parent = {neg_goal: None}             # clause -> (p1, p2, theta)
    seen = {canon(c) for c in kb} | {canon(neg_goal)}
    support = [neg_goal]                  # clauses derived from the negated goal
    steps = 0
    i = 0
    while i < len(support):
        c1 = support[i]; i += 1
        for c2 in kb + support[:i]:
            for res, theta, l1, l2 in resolve(c1, c2):
                steps += 1
                if steps > max_steps:
                    if verbose: print("Step limit reached - giving up.")
                    return False
                if is_tautology(res) or canon(res) in seen:
                    continue
                seen.add(canon(res))
                parent[res] = (c1, c2, theta)
                support.append(res)
                if not res:
                    if verbose:
                        print_proof(res, parent)
                        print("\nEmpty clause derived -> contradiction.")
                        print(f"Hence proved: {show_lit(goal)}")
                    return True
    if verbose:
        print("No new clauses can be generated (KB saturated).")
        print(f"Cannot prove: {show_lit(goal)}")
    return False

def print_proof(empty, parent):
    """Walk back from the empty clause and print the resolution chain."""
    chain = []
    c = empty
    while parent.get(c):
        p1, p2, theta = parent[c]
        chain.append((p1, p2, theta, c))
        c = p1
    for k, (p1, p2, theta, res) in enumerate(reversed(chain), 1):
        th = {a.split('_')[0]: walk(a, theta) for a in theta if not is_var(walk(a, theta))}
        print(f"Step {k}: [{show_clause(clean_names(p1))}]  +  [{show_clause(clean_names(p2))}]")
        print(f"        theta = {th if th else '{}'}")
        print(f"        => {show_clause(clean_names(res))}\n")

kb = [
    "food(x) => likes(John, x)",                    
    "food(Apple) & food(Vegetables)",               
    "eats(x, y) & ~killed(x) => food(y)",          
    "eats(Anil, Peanuts) & alive(Anil)",            
    "eats(Anil, x) => eats(Harry, x)",              
    "~killed(x) => alive(x)",                       
    "alive(x) => ~killed(x)",                       
]

print("=" * 65)
print("MAIN PROBLEM: Prove likes(John, Peanuts)")
print("=" * 65)
resolution_prove(kb, "likes(John, Peanuts)")

def run_case(title, kb_s, q):
    print("\n" + "=" * 65)
    print("EDGE CASE:", title, "| Query:", q)
    print("=" * 65)
    ok = resolution_prove(kb_s, q, verbose=False)
    print("RESULT:", "PROVED" if ok else "NOT PROVED")

run_case("Query is directly a fact", kb, "food(Apple)")
run_case("Two-step chain", kb, "likes(John, Apple)")
run_case("Derived via Harry rule", kb, "eats(Harry, Peanuts)")
run_case("Unprovable query", kb, "likes(John, Harry)")
run_case("KB implies the opposite (Anil alive => not killed)", kb, "killed(Anil)")
run_case("Empty KB", [], "likes(John, Peanuts)")