import json, re
t = open('Scripts/_probe_floor_out.json', encoding='utf-8').read()
start = t.index('{"returnValue":"')
# the json object is on the line starting with {"returnValue":
line = t[start:].strip()
outer = json.loads(line)
obj = json.loads(outer['returnValue'])
rows = obj['rows']; x0 = obj['x0']; y0 = obj['y0']; step = obj['step']
print('rows', len(rows), 'cols', len(rows[0]))
grid = []
for row in rows:
    grid.append([None if ch == '~' else (ord(ch)-33)*10-400 for ch in row])
json.dump({'x0': x0, 'y0': y0, 'step': step, 'grid': grid}, open('Scripts/_floor_grid.json', 'w'))
for r in range(len(grid)-1, -1, -1):
    line = ''
    for c in range(len(grid[0])):
        z = grid[r][c]
        if z is None: line += ' '
        elif z < -50: line += '#'
        elif z < 60: line += '.'
        else: line += 'o'
    print(line)
