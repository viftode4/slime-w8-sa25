# GF(2) flip-graph walk for binary polynomial multiplication of width n.
# Tensor: T[i][j][k] = 1 iff i + j == k, i,j < n, k < 2n-1.
# Usage: python3 flipfrom.py n steps seed plateau startfile  (startfile: hex a b c per line)
import random, sys

def target(n):
    return {(i, j, i + j) for i in range(n) for j in range(n)}

def verify(terms, n):
    acc = set()
    for a, b, c in terms:
        for i in range(n):
            if a >> i & 1:
                for j in range(n):
                    if b >> j & 1:
                        for k in range(2 * n - 1):
                            if c >> k & 1:
                                acc ^= {(i, j, k)}
    return acc == target(n)

def load(path):
    out = []
    for line in open(path):
        p = line.split()
        if len(p) == 3:
            out.append(tuple(int(x, 16) for x in p))
    return out

def walk(n, steps, seed, plateau, start=None):
    rnd = random.Random(seed)
    terms = list(start) if start else [(1 << i, 1 << j, 1 << (i + j)) for i in range(n) for j in range(n)]
    best = list(terms)
    stale = 0
    for _ in range(steps):
        # reduction: merge two terms sharing two factors
        merged = False
        for x in range(len(terms)):
            for y in range(x + 1, len(terms)):
                a1, b1, c1 = terms[x]; a2, b2, c2 = terms[y]
                if a1 == a2 and b1 == b2:
                    terms[x] = (a1, b1, c1 ^ c2); del terms[y]; merged = True; break
                if a1 == a2 and c1 == c2:
                    terms[x] = (a1, b1 ^ b2, c1); del terms[y]; merged = True; break
                if b1 == b2 and c1 == c2:
                    terms[x] = (a1 ^ a2, b1, c1); del terms[y]; merged = True; break
            if merged: break
        terms = [t for t in terms if all(t)]
        if merged:
            stale = 0
            if len(terms) < len(best): best = list(terms)
            continue
        # flip: pick random pair sharing one factor
        pairs = []
        for x in range(len(terms)):
            for y in range(x + 1, len(terms)):
                a1, b1, c1 = terms[x]; a2, b2, c2 = terms[y]
                if a1 == a2: pairs.append((x, y, 0))
                if b1 == b2: pairs.append((x, y, 1))
                if c1 == c2: pairs.append((x, y, 2))
        if not pairs or stale > plateau:
            # plus transition: a b c + a' b' c' = (a+a') b c + a' (b+b') c + a' b' (c+c')
            if len(terms) > 90: break
            x, y = rnd.sample(range(len(terms)), 2)
            a1, b1, c1 = terms[x]; a2, b2, c2 = terms[y]
            terms[x] = (a1 ^ a2, b1, c1)
            terms[y] = (a2, b1 ^ b2, c1)
            terms.append((a2, b2, c1 ^ c2))
            stale = 0
            continue
        x, y, f = rnd.choice(pairs)
        t, s = list(terms[x]), list(terms[y])
        # shared factor index f; flip: t[g] += s[g], s[h] += t[h] for g,h the other two
        g, h = [m for m in range(3) if m != f][0], [m for m in range(3) if m != f][1]
        t[g] ^= s[g]
        s[h] ^= t[h]
        terms[x], terms[y] = tuple(t), tuple(s)
        stale += 1
        if len(terms) < len(best): best = list(terms)
    return best

if __name__ == "__main__":
    n, steps, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    plateau = int(sys.argv[4]) if len(sys.argv) > 4 else 200
    start = load(sys.argv[5]) if len(sys.argv) > 5 else None
    best = walk(n, steps, seed, plateau, start)
    ok = verify(best, n)
    print(f"n={n} seed={seed} best_rank={len(best)} verified={ok}")
    if ok and len(best) <= 25:
        with open(f"flip_{len(best)}_{seed}.txt", "w") as f:
            for a, b, c in best: f.write(f"{a:x} {b:x} {c:x}\n")
