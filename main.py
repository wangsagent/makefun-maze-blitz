from os import listdir

# Tables turning the marked grid into binary strings for int(..., 2):
# '.' open, '#' wall, 'A' visited from S, 'B' visited from E.
TAB_OPEN = bytes.maketrans(b".#AB", b"1011")
TAB_A = bytes.maketrans(b".#AB", b"0010")
TAB_B = bytes.maketrans(b".#AB", b"0001")


def bitset_finish(g, w, va, vb, sa, sb, da, db):
    # va/vb are visited masks; expanding a mask by one step in all four
    # directions and masking out walls/visited gives exactly the next
    # BFS level. Expand whichever side's last level was smaller.
    openm = int(g.translate(TAB_OPEN), 2)
    while True:
        if sb < sa:
            va, vb = vb, va
            sa, sb = sb, sa
            da, db = db, da
        nf = ((va << 1) | (va >> 1) | (va << w) | (va >> w)) & openm & ~va
        if nf & vb:
            return da + db + 1
        if not nf:
            return -1
        va |= nf
        da += 1
        sa = nf.bit_count()


def solve_maze(lines, start, r, c):
    # Flat grid padded with a wall border, so neighbours are x-w, x+w,
    # x-1, x+1 with no edge checks. Visited cells are marked in place:
    # 'A' from the S side, 'B' from the E side.
    w = c + 2
    g = bytearray(b"#" * (w * (r + 2)))
    s = e = -1
    for i in range(r):
        row = lines[start + i]
        base = (i + 1) * w + 1
        g[base:base + c] = row
        if s < 0:
            j = row.find(83)
            if j >= 0:
                s = base + j
        if e < 0:
            j = row.find(69)
            if j >= 0:
                e = base + j
    g[s] = 65
    g[e] = 66

    # Bidirectional BFS, always expanding the smaller frontier one whole
    # level at a time. When a generated cell carries the other side's
    # mark, da + db + 1 is the exact distance: any shorter path would
    # have a cell already marked by both sides, which the generation
    # checks would have caught.
    fa = [s]
    fb = [e]
    da = db = 0
    ma, mb = 65, 66
    # Once both frontiers are wide, bitset expansion (C-speed big-int
    # shifts) beats per-cell Python; narrow-frontier mazes (corridors,
    # pockets) never reach this and stay on the cell loop.
    thresh = (r * c) // 350
    if thresh < 20:
        thresh = 20
    while fa and fb:
        if len(fa) > thresh and len(fb) > thresh:
            va = int(g.translate(TAB_A), 2)
            vb = int(g.translate(TAB_B), 2)
            if ma == 66:
                va, vb = vb, va
            return bitset_finish(g, w, va, vb, len(fa), len(fb), da, db)
        if len(fb) < len(fa):
            fa, fb = fb, fa
            da, db = db, da
            ma, mb = mb, ma
        if len(fa) == 1:
            # Corridor walk: a lone frontier cell with exactly one open
            # neighbour can be followed step by step without building
            # frontier lists. A dead end exhausts this side's component.
            x = fa[0]
            while True:
                cnt = 0
                nxt = 0
                y = x - w
                v = g[y]
                if v == 46:
                    cnt = 1
                    nxt = y
                elif v == mb:
                    return da + db + 1
                y = x + w
                v = g[y]
                if v == 46:
                    cnt += 1
                    nxt = y
                elif v == mb:
                    return da + db + 1
                y = x - 1
                v = g[y]
                if v == 46:
                    cnt += 1
                    nxt = y
                elif v == mb:
                    return da + db + 1
                y = x + 1
                v = g[y]
                if v == 46:
                    cnt += 1
                    nxt = y
                elif v == mb:
                    return da + db + 1
                if cnt == 1:
                    g[nxt] = ma
                    x = nxt
                    da += 1
                    continue
                if cnt == 0:
                    return -1
                break
            fa = [x]
        na = []
        ap = na.append
        for x in fa:
            y = x - w
            v = g[y]
            if v == 46:
                g[y] = ma
                ap(y)
            elif v == mb:
                return da + db + 1
            y = x + w
            v = g[y]
            if v == 46:
                g[y] = ma
                ap(y)
            elif v == mb:
                return da + db + 1
            y = x - 1
            v = g[y]
            if v == 46:
                g[y] = ma
                ap(y)
            elif v == mb:
                return da + db + 1
            y = x + 1
            v = g[y]
            if v == 46:
                g[y] = ma
                ap(y)
            elif v == mb:
                return da + db + 1
        fa = na
        da += 1
    return -1


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    lines = data.split(b"\n")
    t = int(lines[0])
    answers = []
    idx = 1
    for _ in range(t):
        head = lines[idx].split()
        idx += 1
        r = int(head[0])
        c = int(head[1])
        answers.append(str(solve_maze(lines, idx, r, c)))
        idx += r
    out = name[:-2] + "out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out, "w") as f:
        f.write("\n".join(answers))
        f.write("\n")


main()
