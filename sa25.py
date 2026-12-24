#!/usr/bin/env python3
"""Simulated annealing repair of a rank-r bilinear decomposition of the full
width-8 binary polynomial product (GF(2)), started from a verified witness
with one product removed.

Tensor target: T[i][j] = e_{i+j} (15-bit), for i,j in 0..7.
State: r triples (a, b, c), a,b 8-bit, c 15-bit.
Cost: sum over (i,j) of popcount(XOR_t [a_t_i & b_t_j] c_t  XOR  e_{i+j}).
Cost 0 = a verified decomposition with r products.

Usage: python3 -I sa25.py WITNESS.txt R SEED SECONDS
Prints the best cost reached and, if 0, writes the decomposition to
sa_R_SEED.txt in the same format as the witness (hex "a b c" lines).
"""
import random
import sys
import time


def load(path):
    rows = []
    for line in open(path):
        if line.strip():
            a, b, c = (int(x, 16) for x in line.split())
            rows.append([a, b, c])
    return rows


def cost(rows):
    tot = 0
    for i in range(8):
        for j in range(8):
            acc = 0
            for a, b, c in rows:
                if (a >> i) & 1 and (b >> j) & 1:
                    acc ^= c
            tot += bin(acc ^ (1 << (i + j))).count("1")
    return tot


def main():
    wit, r, seed, secs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    rng = random.Random(seed)
    base = load(wit)
    rows = [list(x) for x in base]
    rng.shuffle(rows)
    rows = rows[:r]
    # pad with random triples if r exceeds the witness length
    while len(rows) < r:
        rows.append([rng.randrange(1, 256), rng.randrange(1, 256), rng.randrange(1, 1 << 15)])
    cur = cost(rows)
    best, best_rows = cur, [list(x) for x in rows]
    t0 = time.time()
    T = 2.0
    steps = 0
    while time.time() - t0 < secs and best > 0:
        steps += 1
        t = rng.randrange(r)
        field = rng.randrange(3)
        bits = 8 if field < 2 else 15
        bit = 1 << rng.randrange(bits)
        old = rows[t][field]
        rows[t][field] = old ^ bit
        new = cost(rows)
        d = new - cur
        if d <= 0 or rng.random() < pow(2.718281828, -d / max(T, 1e-3)):
            cur = new
            if cur < best:
                best, best_rows = cur, [list(x) for x in rows]
        else:
            rows[t][field] = old
        T = max(0.05, T * 0.99995)
    print(f"r={r} seed={seed} steps={steps} best_cost={best} time={time.time()-t0:.0f}s")
    if best == 0:
        out = f"sa_{r}_{seed}.txt"
        with open(out, "w") as f:
            for a, b, c in best_rows:
                f.write(f"{a:x} {b:x} {c:x}\n")
        print("wrote", out)


if __name__ == "__main__":
    main()
