"""Small two-layer grid router (A*, 0.2 mm grid) for the carrier board."""
import heapq, math, random

G = 0.2


class Router:
    def __init__(self, w, h, pads, holes, clearance=0.22, edge=0.6, via=0.8, drill=0.4):
        """pads: dict(net, x, y, hw, hh, layers=(0,1), key). holes: (x, y, d)."""
        self.w, self.h, self.pads, self.holes = w, h, pads, holes
        self.cl, self.edge, self.via, self.drill = clearance, edge, via, drill
        self.smd = [p for p in pads if len(p['layers']) == 1]
        self.nx, self.ny = int(w/G)+1, int(h/G)+1

    def blocked(self, net, half, tracks, vias):
        """Cells where copper of this half width may not have its centre."""
        nx, ny = self.nx, self.ny
        b = [bytearray(nx*ny), bytearray(nx*ny)]
        e = self.edge + half

        def rect(layer, x, y, hw, hh, grow):
            for j in range(max(0, math.ceil((y-hh-grow)/G)), min(ny-1, math.floor((y+hh+grow)/G))+1):
                dy = max(0, abs(j*G-y)-hh)
                for i in range(max(0, math.ceil((x-hw-grow)/G)), min(nx-1, math.floor((x+hw+grow)/G))+1):
                    dx = max(0, abs(i*G-x)-hw)
                    if dx*dx+dy*dy < grow*grow-1e-9:
                        b[layer][j*nx+i] = 1

        for l in (0, 1):
            for j in range(ny):
                for i in range(nx):
                    if not (e <= i*G <= self.w-e and e <= j*G <= self.h-e):
                        b[l][j*nx+i] = 1
            for x, y, d in self.holes:
                rect(l, x, y, 0, 0, d/2+0.3+half)
        for p in self.pads:
            if p['net'] != net:
                for l in p['layers']:
                    rect(l, p['x'], p['y'], p['hw'], p['hh'], self.cl+half)
        for n, l, x0, y0, x1, y1, tw in tracks:
            if n != net:
                g = self.cl+half+tw/2
                L = math.hypot(x1-x0, y1-y0)
                for j in range(max(0, int((min(y0, y1)-g)/G)), min(ny-1, int((max(y0, y1)+g)/G)+1)+1):
                    for i in range(max(0, int((min(x0, x1)-g)/G)), min(nx-1, int((max(x0, x1)+g)/G)+1)+1):
                        px, py = i*G-x0, j*G-y0
                        t = max(0, min(1, (px*(x1-x0)+py*(y1-y0))/(L*L))) if L else 0
                        if math.hypot(px-t*(x1-x0), py-t*(y1-y0)) < g-1e-9:
                            b[l][j*nx+i] = 1
        for n, x, y in vias:
            if n != net:
                for l in (0, 1):
                    rect(l, x, y, 0, 0, self.via/2+self.cl+half)
        return b

    def net_cells(self, p):
        """Grid cells nearest the pad centre; route() adds the last bit from the exact centre."""
        i, j = round(p['x']/G), round(p['y']/G)
        return [(l, i, j) for l in p['layers']]

    def via_ok(self, bv, vias, drilled, i, j):
        k = j*self.nx+i
        if bv[0][k] or bv[1][k]:
            return False
        x, y = i*G, j*G
        if any(max(0, abs(x-p['x'])-p['hw'])**2+max(0, abs(y-p['y'])-p['hh'])**2 < (self.via/2+0.1)**2 for p in self.smd):
            return False
        return all(math.hypot(x-a, y-c) >= (d+self.drill)/2+0.3 for a, c, d in drilled) and \
            all(math.hypot(x-a, y-c) >= self.drill+0.3 for _, a, c in vias)

    def search(self, src, dst, b, bv, vias, drilled):
        """A* from a cell set to a cell set, or to any place a via fits (dst None)."""
        nx = self.nx
        if dst:
            xs, ys = [c[1] for c in dst], [c[2] for c in dst]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)

            def est(i, j):
                dx, dy = max(x0-i, 0, i-x1), max(y0-j, 0, j-y1)
                return max(dx, dy)+0.414*min(dx, dy)
        else:
            def est(i, j):
                return 0
        dist, prev, q = {}, {}, []
        for c in src:
            dist[c] = 0
            heapq.heappush(q, (est(c[1], c[2]), 0, c))
        while q:
            _, d, c = heapq.heappop(q)
            if d > dist[c]:
                continue
            l, i, j = c
            if (dst and c in dst) or (not dst and self.via_ok(bv, vias, drilled, i, j)):
                path = [c]
                while c in prev:
                    c = prev[c]
                    path.append(c)
                return path[::-1]
            for di, dj, k in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.42), (1, -1, 1.42), (-1, 1, 1.42), (-1, -1, 1.42)):
                n = (l, i+di, j+dj)
                if 0 <= n[1] < nx and 0 <= n[2] < self.ny and not b[l][n[2]*nx+n[1]] and d+k < dist.get(n, 1e9)-1e-9:
                    dist[n], prev[n] = d+k, c
                    heapq.heappush(q, (d+k+est(n[1], n[2]), d+k, n))
            n = (1-l, i, j)
            if dst and d+12 < dist.get(n, 1e9) and self.via_ok(bv, vias, drilled, i, j):
                dist[n], prev[n] = d+12, c
                heapq.heappush(q, (d+12+est(i, j), d+12, n))
        return None

    def route(self, order, widths, ground):
        tracks, vias = [], []
        drilled = [(p['x'], p['y'], p['drill']) for p in self.pads if p.get('drill')] + list(self.holes)
        for net in order + [ground]:
            half = widths.get(net, 0.3)/2
            b, bv = self.blocked(net, half, tracks, vias), self.blocked(net, self.via/2, tracks, vias)
            pads = [p for p in self.pads if p['net'] == net]
            # ground is a pour on both layers: only stitch its surface pads down with a via
            pads = [p for p in pads if not p.get('extra')]
            for p in pads:
                gx, gy = round(p['x']/G)*G, round(p['y']/G)*G
                if math.hypot(gx-p['x'], gy-p['y']) > 1e-3 and not (net == ground and len(p['layers']) == 2):
                    for l in p['layers']:
                        tracks.append((net, l, p['x'], p['y'], gx, gy, half*2))
            jobs = [p for p in pads if len(p['layers']) == 1] if net == ground else pads[1:]
            tree = set() if net == ground else set(self.net_cells(pads[0]))
            if net != ground:
                jobs.sort(key=lambda p: math.hypot(p['x']-pads[0]['x'], p['y']-pads[0]['y']))
            for p in jobs:
                cells = self.net_cells(p)
                path = self.search(cells, None if net == ground else tree, b, bv, vias, drilled)
                if not path:
                    return None, net
                new, run = [], [path[0]]
                for a, c in zip(path, path[1:]):
                    if a[0] != c[0]:
                        vias.append((net, a[1]*G, a[2]*G))
                        new.append(run)
                        run = [c]
                    else:
                        run.append(c)
                new.append(run)
                if net == ground:
                    vias.append((net, path[-1][1]*G, path[-1][2]*G))
                for run in new:
                    s = 0
                    for k in range(1, len(run)):
                        if k == len(run)-1 or (run[k+1][1]-run[k][1], run[k+1][2]-run[k][2]) != (run[k][1]-run[k-1][1], run[k][2]-run[k-1][2]):
                            tracks.append((net, run[0][0], run[s][1]*G, run[s][2]*G, run[k][1]*G, run[k][2]*G, half*2))
                            s = k
                tree |= set(path) | set(cells)
        return (tracks, vias), None

    def solve(self, nets, widths, ground, tries=60, seed=1):
        rnd = random.Random(seed)

        def span(n):
            q = [p for p in self.pads if p['net'] == n]
            return max(p['x'] for p in q)-min(p['x'] for p in q)+max(p['y'] for p in q)-min(p['y'] for p in q)
        order = sorted(nets, key=lambda n: (-widths.get(n, 0.3), span(n)))
        for t in range(tries):
            r, bad = self.route(order, widths, ground)
            if r:
                print(f'routed after {t+1} tries: {len(r[0])} track pieces, {len(r[1])} vias')
                return r
            if bad == ground:
                rnd.shuffle(order)
            else:   # the net that failed goes earlier next time
                i = order.index(bad)
                order.insert(rnd.randrange(0, i) if i else 0, order.pop(i))
        raise SystemExit(f'not routed, last failure {bad}')
