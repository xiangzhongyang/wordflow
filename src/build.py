import json, re, os, base64
parts = ['src/part1_head.html','src/part2_body.html','src/part3_data.js.html','src/part4_feed.js.html','src/part5_app.js.html']
html = ''.join(open(p, encoding='utf-8').read() for p in parts)
dict_js = open('src/dict.json', encoding='utf-8').read().replace('</', '<\\/')
pool_js = open('src/pool.json', encoding='utf-8').read().replace('</', '<\\/')
ant_js = open('src/ant.json', encoding='utf-8').read().replace('</', '<\\/')
mnem_js = open('src/mnem.json', encoding='utf-8').read().replace('</', '<\\/')

def data_uri(p):
    if not os.path.exists(p):
        return ''
    with open(p,'rb') as f:
        return 'data:image/webp;base64,' + base64.b64encode(f.read()).decode('ascii')

fx1 = data_uri('src/fx/atlas1.webp')
fx2 = data_uri('src/fx/atlas2.webp')

html = (html.replace('__DICT_JSON__', dict_js)
            .replace('__POOL_JSON__', pool_js)
            .replace('__ANT_JSON__', ant_js)
            .replace('__MNEM_JSON__', mnem_js)
            .replace('__FX_ATLAS1__', fx1)
            .replace('__FX_ATLAS2__', fx2))
out = '词流-刷词单词本.html'
open(out,'w',encoding='utf-8').write(html)
print('built', out, round(os.path.getsize(out)/1024/1024,2), 'MB', '| fx:', len(fx1)//1024, 'KB', len(fx2)//1024, 'KB')
