import json, re, os
parts = ['src/part1_head.html','src/part2_body.html','src/part3_data.js.html','src/part4_feed.js.html','src/part5_app.js.html']
html = ''.join(open(p, encoding='utf-8').read() for p in parts)
dict_js = open('src/dict.json', encoding='utf-8').read().replace('</', '<\\/')
pool_js = open('src/pool.json', encoding='utf-8').read().replace('</', '<\\/')
ant_js = open('src/ant.json', encoding='utf-8').read().replace('</', '<\\/')
mnem_js = open('src/mnem.json', encoding='utf-8').read().replace('</', '<\\/')
html = html.replace('__DICT_JSON__', dict_js).replace('__POOL_JSON__', pool_js).replace('__ANT_JSON__', ant_js).replace('__MNEM_JSON__', mnem_js)
out = '词流-刷词单词本.html'
open(out,'w',encoding='utf-8').write(html)
print('built', out, round(os.path.getsize(out)/1024/1024,2), 'MB')
