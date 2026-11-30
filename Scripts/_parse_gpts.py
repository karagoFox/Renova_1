import json

def parse_file(path):
    t = open(path, encoding='utf-8').read()
    out = {}
    i = 0
    marker = '\\"Room_'
    while True:
        i = t.find(marker, i)
        if i < 0:
            break
        j = i + 2  # at 'Room_'
        room = t[j:j+7]
        k = t.find('\\"', j + 7)  # closing quote of key
        # expect ': ' then opening '\"' of value
        vstart = t.find('\\"', k + 2)
        if not t[vstart-2:vstart] == ': ':
            i = j
            continue
        # value runs until next '\"' that is followed by ',' or '}'
        p = vstart + 2
        chars = []
        while p < len(t) - 1:
            if t[p] == '\\' and t[p+1] == '"':
                nxt = t[p+2] if p+2 < len(t) else ''
                if nxt in (',', '}'):
                    break
            chars.append(t[p])
            p += 1
        s = ''.join(chars)
        pts = []
        ok = True
        for tok in s.split(';'):
            if tok:
                parts = tok.split(',')
                if len(parts) != 3:
                    ok = False
                    break
                try:
                    pts.append(tuple(int(v) for v in parts))
                except ValueError:
                    ok = False
                    break
        if ok and pts:
            out[room] = pts
        i = p + 2
    return out

d1 = parse_file('Scripts/_gpts_out.json')
d2 = parse_file('Scripts/_gpts_out2.json')
d1.update(d2)
json.dump(d1, open('Scripts/_growth_pts.json', 'w'))
for room in sorted(d1):
    pts = d1[room]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    zs = [p[2] for p in pts]
    print('%s n=%d  x %d..%d  y %d..%d  z %d..%d' % (room, len(pts), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
