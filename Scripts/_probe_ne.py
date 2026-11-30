import json

fg = json.load(open('Scripts/_floor_grid.json'))
x0, y0, step = fg['x0'], fg['y0'], fg['step']
grid = fg['grid']

def show(rx0, rx1, ry0, ry1, title):
    print('=== %s  x %d..%d  y %d..%d' % (title, rx0, rx1, ry0, ry1))
    c0 = int((rx0-x0)/step); c1 = int((rx1-x0)/step)
    r0 = int((ry0-y0)/step); r1 = int((ry1-y0)/step)
    print('    ' + ''.join(str((x0+c*step)//1000 % 10) for c in range(c0, c1+1)))
    for r in range(r1, r0-1, -1):
        line = ''
        for c in range(c0, c1+1):
            z = grid[r][c]
            if z is None: line += ' '
            elif z < -50: line += '#'
            elif z < 60: line += '.'
            else: line += 'o'
        print('%4d|%s' % (y0+r*step, line))

# СВ область (предположительно R16)
show(4200, 7000, 4200, 6400, 'NE / R16?')
# полоса коридора y 2400..3100
show(3400, 5600, 2400, 3100, 'corridor band y2400-3100')
