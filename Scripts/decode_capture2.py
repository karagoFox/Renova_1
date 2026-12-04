import json, glob, base64, os, sys
pat = sys.argv[1]
out = sys.argv[2]
p = glob.glob(r'E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/sessions/wd_renova-5.8_ac020dc2fc6c/conv-5f9da410429c01743f266ff5/agents/main/tool-results/*' + pat + '*')[0]
p2 = '\\\\?\\' + os.path.abspath(p)
d = json.load(open(p2, encoding='utf-8'))
rv = d['returnValue']
data = rv['image']['data'] if 'image' in rv else rv['data']
open(out, 'wb').write(base64.b64decode(data))
print('ok', len(data))
