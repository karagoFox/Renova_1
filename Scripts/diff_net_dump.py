# -*- coding: utf-8 -*-
"""Сверка дампов after_pipes_fix vs after_network: ожидается ровно +72 (сеть), без прочих изменений."""
import json
A = json.load(open('level_dump_full_2026-11-15_after_pipes_fix.json', encoding='utf-8'))['actors']
B = json.load(open('level_dump_full_2026-11-15_after_network.json', encoding='utf-8'))['actors']
def key(a): return a['label']
ma = {key(a): a for a in A}
mb = {key(a): a for a in B}
sa, sb = set(ma), set(mb)
added = sb - sa
removed = sa - sb
common = sa & sb
moved = []
for k in common:
    a, b = ma[k], mb[k]
    for f in ('loc', 'rot', 'scale'):
        if any(abs(x-y) > 0.6 for x, y in zip(a[f], b[f])):
            moved.append((k, f, a[f], b[f]))
            break
print(f'база: {len(A)}, после: {len(B)}')
print(f'добавлено: {len(added)}, удалено: {len(removed)}, изменено: {len(moved)}')
net = sorted(k for k in added if k.startswith('АМ_Сеть_'))
other_added = sorted(k for k in added if not k.startswith('АМ_Сеть_'))
print(f'  из них сеть АМ_Сеть_: {len(net)}, прочие: {len(other_added)}')
for k in other_added: print('  ПРОЧИЙ ДОБАВЛЕННЫЙ:', k)
for k in removed: print('  УДАЛЁН:', k)
for k, f, va, vb in moved[:10]: print('  ИЗМЕНЁН:', k, f, va, '->', vb)
