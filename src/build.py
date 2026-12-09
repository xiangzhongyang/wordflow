import json, re, os, base64
parts = ['src/part1_head.html','src/part2_body.html','src/part3_data.js.html','src/part4_feed.js.html','src/part5_app.js.html']
# ---- 用官方四六级词表补全：把「六级★」词补进词库（protocol 这类被旧标签漏掉的词） ----
CET_URL = ('https://raw.githubusercontent.com/exam-data/CETVocabulary/'
           '1d8547ce8042380b41759f53a63d1beb6bfd72c1/cet_full_list.json')

def load_cet():
    path = 'src/cet_full.json'
    if not os.path.exists(path):
        import urllib.request
        try:
            urllib.request.urlretrieve(CET_URL, path)
        except Exception as e:
            print('cet list download failed:', e)
            return None
    try:
        data = json.load(open(path, encoding='utf-8'))
        return data.get('四六级词汇词频排序表') or list(data.values())[0]
    except Exception as e:
        print('cet list parse failed:', e)
        return None

def augment(dict_list, pool_list):
    rows = load_cet()
    if not rows:
        return dict_list, pool_list
    six = {str(r.get('单词','')).lower(): r for r in rows if r.get('六级') == '★' and r.get('单词')}
    idx = {e[0].lower(): e for e in dict_list}
    for w, e in idx.items():
        if w in six:
            tags = list(e[5]) if isinstance(e[5], list) else []
            if 'cet6' not in tags:
                tags.insert(0, 'cet6')
                e[5] = tags
    have = set(idx)
    miss = [(w, r) for w, r in six.items() if w not in have]
    miss.sort(key=lambda t: -(t[1].get('词频') or 0))
    for w, r in miss:
        ph = str(r.get('英式音标') or '').split(';')[0].strip()
        zh = str(r.get('释义') or '').strip()
        exs = [str(r.get('例句') or '').strip(), str(r.get('例句翻译') or '').strip()]
        entry = [r.get('单词'), ph, zh, '', '', ['cet6'], 0, 0, exs]
        dict_list.append(entry)
        pool_list.append(entry[0])
    print('cet6 augment: +%d words, dict=%d, pool=%d' % (len(miss), len(dict_list), len(pool_list)))
    return dict_list, pool_list

html = ''.join(open(p, encoding='utf-8').read() for p in parts)
_D = augment(json.load(open('src/dict.json', encoding='utf-8')), json.load(open('src/pool.json', encoding='utf-8'))['list'])
dict_js = json.dumps(_D[0], ensure_ascii=False, separators=(',',':')).replace('</', '<\\/')
pool_js = json.dumps({'list': _D[1]}, ensure_ascii=False, separators=(',',':')).replace('</', '<\\/')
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
