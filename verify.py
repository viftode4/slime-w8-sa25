import sys
def load(p):
    return [tuple(int(x,16) for x in l.split()) for l in open(p) if l.strip()]
rows = load(sys.argv[1])
ok = True
for i in range(8):
    for j in range(8):
        acc = 0
        for a,b,c in rows:
            if (a>>i)&1 and (b>>j)&1: acc ^= c
        if acc != (1 << (i+j)): ok = False
print("products", len(rows), "verified", ok)
