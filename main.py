import os

BITS = [1 << i for i in range(40)]


def cover_by_mis_branch(n, adj):
    """Minimum vertex cover = n - maximum independent set.

    Branch and bound over bitmasks for very sparse graphs: an isolated
    vertex or a leaf is always taken into the independent set (swapping a
    leaf's neighbour for the leaf never shrinks one); otherwise branch on
    a highest-degree vertex, taking it or leaving it out.
    """
    best = 0

    def search(alive, taken):
        nonlocal best
        while True:
            if not alive:
                if taken > best:
                    best = taken
                return
            if taken + alive.bit_count() <= best:
                return
            leaf_bit = 0
            leaf_nb = 0
            chosen_bit = 0
            chosen_deg = -1
            rest = alive
            while rest:
                bit = rest & -rest
                rest ^= bit
                nb = adj[bit.bit_length() - 1] & alive
                deg = nb.bit_count()
                if deg <= 1:
                    leaf_bit = bit
                    leaf_nb = nb
                    break
                if deg > chosen_deg:
                    chosen_deg = deg
                    chosen_bit = bit
            if leaf_bit:
                taken += 1
                alive &= ~(leaf_bit | leaf_nb)
                continue
            break
        v = chosen_bit.bit_length() - 1
        search(alive & ~(chosen_bit | adj[v]), taken + 1)
        search(alive ^ chosen_bit, taken)

    search((1 << n) - 1, 0)
    return n - best


def cover_by_complement_clique(n, adj, degs):
    """Minimum vertex cover = n - maximum clique of the complement graph.

    Bitset branch and bound: candidates are greedily coloured (a colour
    class is an independent set in the complement, i.e. a clique in the
    original graph, so it contributes at most one vertex to the clique),
    and the colour numbers bound every branch. When degrees vary a lot,
    vertices are renumbered by ascending original degree first, which
    makes the greedy colouring pick high complement-degree vertices early.
    """
    full = (1 << n) - 1
    if max(degs) - min(degs) > 2 and sum(degs) <= 18 * n:
        order_v = sorted(range(n), key=degs.__getitem__)
        pos = [0] * n
        for i, v in enumerate(order_v):
            pos[v] = i
        cadj = [0] * n
        for i, v in enumerate(order_v):
            mapped = 0
            nb = adj[v]
            while nb:
                bit = nb & -nb
                nb ^= bit
                mapped |= BITS[pos[bit.bit_length() - 1]]
            cadj[i] = full ^ mapped ^ BITS[i]
    else:
        cadj = [full ^ adj[v] ^ BITS[v] for v in range(n)]

    # Greedy clique in the complement: a lower bound to prune against.
    best = 0
    cand = full
    while cand:
        bit = cand & -cand
        best += 1
        cand &= cadj[bit.bit_length() - 1]

    def colour_sort(candidates):
        order = []
        colours = []
        colour = 0
        uncoloured = candidates
        while uncoloured:
            colour += 1
            avail = uncoloured
            while avail:
                bit = avail & -avail
                order.append(bit.bit_length() - 1)
                colours.append(colour)
                uncoloured ^= bit
                avail ^= bit
                avail &= ~cadj[order[-1]]
        return order, colours

    def expand(size, order, colours, remaining):
        nonlocal best
        for i in range(len(order) - 1, -1, -1):
            if size + colours[i] <= best:
                return
            v = order[i]
            remaining ^= BITS[v]
            new_candidates = remaining & cadj[v]
            if new_candidates:
                sub_order, sub_colours = colour_sort(new_candidates)
                expand(size + 1, sub_order, sub_colours, new_candidates)
            elif size + 1 > best:
                best = size + 1

    order, colours = colour_sort(full)
    expand(0, order, colours, full)
    return n - best


def cover_of_component(n, adj):
    degs = [a.bit_count() for a in adj]
    if sum(degs) < 2.2 * n:
        return cover_by_mis_branch(n, adj)
    return cover_by_complement_clique(n, adj, degs)


def min_vertex_cover(n, adj):
    """Split into connected components and solve each one apart."""
    full = (1 << n) - 1
    seen = 0
    components = []
    while seen != full:
        seed = (full ^ seen) & -(full ^ seen)
        comp = seed
        frontier = seed
        while frontier:
            reached = 0
            rest = frontier
            while rest:
                bit = rest & -rest
                rest ^= bit
                reached |= adj[bit.bit_length() - 1]
            frontier = reached & ~comp
            comp |= frontier
        seen |= comp
        components.append(comp)
    if len(components) == 1:
        return cover_of_component(n, adj)
    total = 0
    for comp in components:
        verts = []
        rest = comp
        while rest:
            bit = rest & -rest
            rest ^= bit
            verts.append(bit.bit_length() - 1)
        k = len(verts)
        if k == 1:
            continue
        pos = {v: i for i, v in enumerate(verts)}
        sub = [0] * k
        for i, v in enumerate(verts):
            mapped = 0
            nb = adj[v] & comp
            while nb:
                bit = nb & -nb
                nb ^= bit
                mapped |= BITS[pos[bit.bit_length() - 1]]
            sub[i] = mapped
        total += cover_of_component(k, sub)
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        numbers = list(map(int, fh.read().split()))
    pos = 1
    answers = []
    for _ in range(numbers[0]):
        n = numbers[pos]
        m = numbers[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = numbers[pos]
            v = numbers[pos + 1]
            pos += 2
            adj[u] |= BITS[v]
            adj[v] |= BITS[u]
        answers.append(str(min_vertex_cover(n, adj)))
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
