import io, hashlib

B = chr(92)
SL = "'</', '<" + B + B + "/'"


def rd(p):
    return io.open(p, encoding='utf-8').read()


def wr(p, s):
    io.open(p, 'w', encoding='utf-8').write(s)


BLOCK = '''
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
'''

# 1) build.py：插入补全模块 + 改两行数据装配
p = 'src/build.py'
s = rd(p)
if 'def augment(' not in s:
    anchor = "parts = ['src/part1_head.html','src/part2_body.html','src/part3_data.js.html','src/part4_feed.js.html','src/part5_app.js.html']"
    assert s.count(anchor) == 1, 'build.py: parts 行没找到'
    s = s.replace(anchor, anchor + BLOCK)
    old_dict = "dict_js = open('src/dict.json', encoding='utf-8').read().replace(" + SL + ")"
    assert s.count(old_dict) == 1, 'build.py: dict_js 行没找到'
    new_tail = ("_D = augment(json.load(open('src/dict.json', encoding='utf-8')), json.load(open('src/pool.json', encoding='utf-8'))['list'])\n"
                "dict_js = json.dumps(_D[0], ensure_ascii=False, separators=(',',':')).replace(" + SL + ")\n"
                "pool_js = json.dumps({'list': _D[1]}, ensure_ascii=False, separators=(',',':')).replace(" + SL + ")")
    s = s.replace(old_dict, new_tail)
    old_pool = "pool_js = open('src/pool.json', encoding='utf-8').read().replace(" + SL + ")\n"
    assert s.count(old_pool) == 1, 'build.py: pool_js 行没找到'
    s = s.replace(old_pool, '')
    wr(p, s)
    print('build.py patched')

# 2) part5：单词本搜不到时回退查词典
p = 'src/part5_app.js.html'
s = rd(p)
o1 = "  const extra=(q&&hasCJK(q)&&!all.length)?zhPoolMatches(q,40):[];"
n1 = ("  let extra=[];\n"
      "  if(q&&!show.length&&(S.bkFilter||'all')==='all'){\n"
      "    const hits = hasCJK(q) ? zhPoolMatches(q,40) : searchDict(q,12);\n"
      "    extra = hits.map(function(x){ return Array.isArray(x)?x[0]:x; });\n"
      "  }")
if o1 in s:
    assert s.count(o1) == 1, 'part5: extra 行不唯一'
    s = s.replace(o1, n1)
elif n1 not in s:
    raise SystemExit('part5: extra 行既没有旧版也没有新版')
o2 = "单词本里没有，词典里按中文找到 "
if o2 in s:
    s = s.replace(o2, "单词本里没有，词典里找到 ")
wr(p, s)

print('md5 build.py', hashlib.md5(rd('src/build.py').encode()).hexdigest())
print('md5 part5  ', hashlib.md5(rd('src/part5_app.js.html').encode()).hexdigest())
