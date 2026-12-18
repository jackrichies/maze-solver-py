import os

_tab = bytearray(b"0" * 256)
for _ch in b".SE":
    _tab[_ch] = 49
BITS = bytes(_tab)


def make_grid(block, cols):
    stride = cols + 1
    grid = bytearray(b"#" * stride)
    grid += block
    if not block.endswith(b"\n"):
        grid += b"\n"
    grid += b"#" * stride
    rows = len(grid) // stride - 2
    grid[stride + cols::stride] = b"#" * (rows + 1)
    return grid, stride


def cell_bfs(block, cols, use_list):
    grid, s = make_grid(block, cols)
    start = grid.find(83)
    target = grid.find(69)
    grid[start] = 35
    g = list(grid) if use_list else grid
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        ap = nxt.append
        for p in frontier:
            n = p - 1
            if g[n] != 35:
                if n == target:
                    return dist
                g[n] = 35
                ap(n)
            n = p + 1
            if g[n] != 35:
                if n == target:
                    return dist
                g[n] = 35
                ap(n)
            n = p - s
            if g[n] != 35:
                if n == target:
                    return dist
                g[n] = 35
                ap(n)
            n = p + s
            if g[n] != 35:
                if n == target:
                    return dist
                g[n] = 35
                ap(n)
        frontier = nxt
    return -1


def bidir_bfs(block, cols, cells):
    grid, s = make_grid(block, cols)
    start = grid.find(83)
    target = grid.find(69)
    grid[start] = 65
    grid[target] = 66
    da = [0] * len(grid)
    db = [0] * len(grid)
    fa = [start]
    fb = [target]
    la = lb = 0
    best = 1 << 30
    narrow = 0
    while fa and fb:
        if la + lb + 1 >= best:
            return best
        if len(fa) <= 8 and len(fb) <= 8:
            narrow += 1
            if narrow > 160 and cells > 20000:
                return cell_bfs(block, cols, True)
        else:
            narrow = 0
        if len(fa) <= len(fb):
            la += 1
            nxt = []
            ap = nxt.append
            for p in fa:
                n = p - 1
                v = grid[n]
                if v == 46:
                    grid[n] = 65
                    da[n] = la
                    ap(n)
                elif v == 66:
                    cand = la + db[n]
                    if cand < best:
                        best = cand
                n = p + 1
                v = grid[n]
                if v == 46:
                    grid[n] = 65
                    da[n] = la
                    ap(n)
                elif v == 66:
                    cand = la + db[n]
                    if cand < best:
                        best = cand
                n = p - s
                v = grid[n]
                if v == 46:
                    grid[n] = 65
                    da[n] = la
                    ap(n)
                elif v == 66:
                    cand = la + db[n]
                    if cand < best:
                        best = cand
                n = p + s
                v = grid[n]
                if v == 46:
                    grid[n] = 65
                    da[n] = la
                    ap(n)
                elif v == 66:
                    cand = la + db[n]
                    if cand < best:
                        best = cand
            fa = nxt
        else:
            lb += 1
            nxt = []
            ap = nxt.append
            for p in fb:
                n = p - 1
                v = grid[n]
                if v == 46:
                    grid[n] = 66
                    db[n] = lb
                    ap(n)
                elif v == 65:
                    cand = lb + da[n]
                    if cand < best:
                        best = cand
                n = p + 1
                v = grid[n]
                if v == 46:
                    grid[n] = 66
                    db[n] = lb
                    ap(n)
                elif v == 65:
                    cand = lb + da[n]
                    if cand < best:
                        best = cand
                n = p - s
                v = grid[n]
                if v == 46:
                    grid[n] = 66
                    db[n] = lb
                    ap(n)
                elif v == 65:
                    cand = lb + da[n]
                    if cand < best:
                        best = cand
                n = p + s
                v = grid[n]
                if v == 46:
                    grid[n] = 66
                    db[n] = lb
                    ap(n)
                elif v == 65:
                    cand = lb + da[n]
                    if cand < best:
                        best = cand
            fb = nxt
    return best if best < (1 << 30) else -1


def astar(block, cols, cells, manh):
    grid, s = make_grid(block, cols)
    start = grid.find(83)
    target = grid.find(69)
    sr, sc = divmod(start, s)
    er, ec = divmod(target, s)
    dist = [-1] * len(grid)
    dist[start] = 0
    cur = [(sr, sc, 0, manh)]
    nxtb = []
    f = manh
    pops = 0
    pop_cap = cells // 6 + 3000
    detour_cap = manh + 450 + int(cells ** 0.5) // 2
    while cur or nxtb:
        if not cur:
            cur, nxtb = nxtb, []
            f += 2
            if f > detour_cap:
                return -2 if pops < 15 * (f - manh) else -3
        r, cc, gg, h = cur.pop()
        p = r * s + cc
        if dist[p] != gg:
            continue
        pops += 1
        if pops > pop_cap:
            return -3
        if pops & 2047 == 0 and pops > cells // 12 and f - manh > 14:
            return -2 if pops < 15 * (f - manh) else -3
        ng = gg + 1
        n = p - s
        if grid[n] != 35:
            if n == target:
                return ng
            if dist[n] < 0 or ng < dist[n]:
                dist[n] = ng
                nh = h - 1 if r > er else h + 1
                ent = (r - 1, cc, ng, nh)
                if nh < h:
                    cur.append(ent)
                else:
                    nxtb.append(ent)
        n = p + s
        if grid[n] != 35:
            if n == target:
                return ng
            if dist[n] < 0 or ng < dist[n]:
                dist[n] = ng
                nh = h - 1 if r < er else h + 1
                ent = (r + 1, cc, ng, nh)
                if nh < h:
                    cur.append(ent)
                else:
                    nxtb.append(ent)
        n = p - 1
        if grid[n] != 35:
            if n == target:
                return ng
            if dist[n] < 0 or ng < dist[n]:
                dist[n] = ng
                nh = h - 1 if cc > ec else h + 1
                ent = (r, cc - 1, ng, nh)
                if nh < h:
                    cur.append(ent)
                else:
                    nxtb.append(ent)
        n = p + 1
        if grid[n] != 35:
            if n == target:
                return ng
            if dist[n] < 0 or ng < dist[n]:
                dist[n] = ng
                nh = h - 1 if cc < ec else h + 1
                ent = (r, cc + 1, ng, nh)
                if nh < h:
                    cur.append(ent)
                else:
                    nxtb.append(ent)
    return -1


def bit_bfs(block, cols, cells):
    stride = cols + 1
    start = block.find(b"S")
    target = block.find(b"E")
    open_mask = int(block.translate(BITS)[::-1], 2)
    frontier = 1 << start
    remaining = open_mask ^ frontier
    tbit = 1 << target
    dist = 0
    sparse_at = cells // 4000 + 2
    while frontier:
        dist += 1
        frontier = ((frontier << 1) | (frontier >> 1)
                    | (frontier << stride) | (frontier >> stride)) & remaining
        if frontier & tbit:
            return dist
        remaining ^= frontier
        if dist >= 384 and dist % 64 == 0 and frontier.bit_count() < sparse_at:
            if remaining.bit_count() > cells // 4:
                return -2
    return -1


def solve(block):
    nl = block.find(b"\n")
    cols = nl if nl >= 0 else len(block)
    rows = (len(block) + 1) // (cols + 1)
    cells = rows * cols
    sp = block.find(b"S")
    ep = block.find(b"E")
    sr, sc = divmod(sp, cols + 1)
    er, ec = divmod(ep, cols + 1)
    manh = abs(sr - er) + abs(sc - ec)
    if manh == 1:
        return 1
    if rows == 1 or cols == 1:
        lo, hi = (sp, ep) if sp < ep else (ep, sp)
        return -1 if b"#" in block[lo:hi] else manh
    walls = block.count(b"#")
    if walls == 0:
        return manh
    share = walls / cells
    if cells <= 2500:
        return cell_bfs(block, cols, False)
    if share < 0.01:
        ans = bit_bfs(block, cols, cells)
        if ans != -2:
            return ans
        return bidir_bfs(block, cols, cells)
    if share <= 0.42:
        ans = astar(block, cols, cells, manh)
        if ans == -2:
            return cell_bfs(block, cols, True)
        if ans == -3:
            ans = bit_bfs(block, cols, cells)
            if ans != -2:
                return ans
            return bidir_bfs(block, cols, cells)
        return ans
    return bidir_bfs(block, cols, cells)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = []
    for block in data.split(b"\n\n"):
        block = block.strip(b"\n")
        if block:
            answers.append(str(solve(block)))
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(("\n".join(answers) + "\n").encode())


main()
