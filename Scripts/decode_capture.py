import json, base64, glob, sys
pat = sys.argv[1]
out = sys.argv[2]
p = glob.glob(r'E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/sessions/wd_renova-5.8_ac020dc2fc6c/conv-5f9da410429c01743f266ff5/agents/main/tool-results/*' + pat + '*')[0]
p2 = '\\\\?\\' + p.replace('/', '\\')
d = json.load(open(p2, encoding='utf-8'))
img = d['returnValue']['image']['data']
open(out, 'wb').write(base64.b64decode(img))
print('ok', len(img))
