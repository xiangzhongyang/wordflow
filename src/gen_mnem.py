# -*- coding: utf-8 -*-
"""Generate a short Chinese memory hook for every word in pool.json.

Strategy, best first:
1. compound split (north + east)
2. prefix + familiar base word (mal + function)
3. prefix + root + suffix (im + press + -ion)
4. root + suffix (ultim + -ate)
5. scene anchor from the example sentence (for words with no transparent parts)

The output is a compact JSON object: word -> [hook, root_family]
"""
import json, re, os, random
from scene_mnem import scene_hook, LETTER_IMAGE, DOUBLE_IMAGE

BASE = os.path.dirname(__file__)
RAW = json.load(open(os.path.join(BASE, 'dict.json')))
POOL = json.load(open(os.path.join(BASE, 'pool.json')))['list']
IDX = {e[0].lower(): e for e in RAW}
POOL_SET = set(POOL)

PREFIX = {
    'ab': '离开', 'abs': '离开', 'ad': '朝向', 'anti': '反对', 'auto': '自己',
    'bene': '好', 'bi': '二', 'circum': '环绕', 'co': '共同', 'col': '共同',
    'com': '共同', 'con': '共同', 'cor': '共同', 'contra': '相反', 'counter': '相反',
    'de': '向下/去除', 'di': '分开', 'dis': '分开/不', 'e': '向外', 'ex': '向外',
    'en': '使进入', 'em': '使进入', 'extra': '以外', 'fore': '在前', 'hyper': '超过',
    'hypo': '在下', 'il': '不', 'im': '向内/不', 'in': '向内/不', 'ir': '不',
    'inter': '之间', 'intra': '内部', 'macro': '大', 'mal': '坏', 'micro': '小',
    'mis': '错误地', 'mono': '单一', 'multi': '多', 'neo': '新', 'non': '不',
    'ob': '反对/朝向', 'omni': '全部', 'out': '超过/向外', 'over': '过度/在上',
    'pan': '全部', 'para': '旁边', 'per': '穿过', 'peri': '周围', 'poly': '多',
    'post': '在后', 'pre': '预先/在前', 'pro': '向前', 're': '回/再', 'retro': '向后',
    'semi': '一半', 'sub': '在下/次级', 'super': '在上/超过', 'sur': '在上/超过',
    'syn': '共同', 'sym': '共同', 'trans': '穿过', 'tri': '三', 'ultra': '超过',
    'un': '不', 'under': '在下/不足', 'uni': '单一',
}

SUFFIX = {
    'ability': '名词，能力', 'ibility': '名词，能力', 'able': '能…的', 'ible': '能…的',
    'ation': '名词', 'ition': '名词', 'ition': '名词', 'ment': '名词', 'ness': '名词',
    'ance': '名词', 'ence': '名词', 'ancy': '名词', 'ency': '名词', 'ship': '名词，状态',
    'hood': '名词，状态', 'dom': '名词，状态', 'ism': '名词，主义', 'ist': '人',
    'ity': '名词', 'ty': '名词', 'cy': '名词', 'ure': '名词', 'age': '名词',
    'er': '人/物', 'or': '人/物', 'ee': '被…者', 'ant': '人/…的', 'ent': '人/…的',
    'ary': '…的/名词', 'ory': '…的/名词', 'al': '…的/名词', 'ial': '…的',
    'ic': '…的', 'ical': '…的', 'ive': '…的', 'ous': '充满…的', 'ful': '充满…的',
    'less': '没有…的', 'ly': '…地/…的', 'ward': '向…', 'wise': '方式',
    'ify': '使…', 'ize': '使…', 'ise': '使…', 'ate': '动词/…的', 'en': '使…',
    'ing': '名词/进行', 'ed': '过去/被…的', 'tion': '名词', 'sion': '名词',
    'ion': '名词', 'ain': '名词',
    'tion': '名词', 'ance': '名词', 'ence': '名词',
}

ROOT = {
    'act': '做', 'ag': '做/驱动', 'alter': '改变/其他', 'am': '爱', 'anim': '生命/精神',
    'ann': '年', 'anthrop': '人', 'aqu': '水', 'arch': '首领/原始', 'aud': '听',
    'bio': '生命', 'brev': '短', 'cad': '落下', 'cas': '落下', 'cap': '拿/抓',
    'cept': '拿/抓', 'cip': '拿/抓', 'ced': '走/让', 'cess': '走/让', 'cent': '百',
    'cern': '分开/筛选', 'cret': '分开/筛选', 'chron': '时间', 'cid': '切/杀',
    'cis': '切/杀', 'circ': '圆/环', 'claim': '喊', 'clam': '喊', 'clar': '清楚',
    'clin': '倾斜', 'clud': '关闭', 'clus': '关闭', 'cogn': '知道', 'cord': '心',
    'cor': '心', 'corp': '身体', 'cred': '相信', 'cur': '跑', 'curr': '跑',
    'curs': '跑', 'cure': '关心/治疗', 'dem': '人民', 'dent': '牙', 'derm': '皮肤',
    'dic': '说', 'dict': '说', 'duc': '引导', 'duct': '引导', 'dur': '持久/硬',
    'equ': '相等', 'fac': '做', 'fect': '做', 'fic': '做', 'fer': '带/拿',
    'fid': '相信', 'fin': '结束/界限', 'firm': '坚固', 'flect': '弯', 'flex': '弯',
    'flu': '流', 'form': '形状', 'fort': '强', 'frag': '破', 'fract': '破',
    'fund': '基础', 'found': '基础', 'gen': '出生/产生', 'geo': '地',
    'grad': '走/步', 'gress': '走/步', 'graph': '写', 'grat': '感谢/喜好',
    'grav': '重', 'hab': '拥有/居住', 'hibit': '拿/持', 'hydr': '水', 'ject': '投',
    'junct': '连接', 'jur': '法律', 'jud': '判断', 'labor': '劳动', 'lect': '选/读',
    'leg': '选/读', 'lig': '选/读', 'lev': '轻/举起', 'liber': '自由',
    'lingu': '语言', 'loc': '地方', 'log': '说/学科', 'luc': '光', 'lumin': '光',
    'man': '手', 'manu': '手', 'mand': '命令', 'mar': '海', 'matr': '母',
    'med': '中间', 'mem': '记忆', 'min': '小', 'mit': '送/放', 'miss': '送/放',
    'mod': '方式/尺度', 'mon': '警告/单一', 'mot': '动', 'mov': '动', 'mut': '改变',
    'nat': '出生', 'nav': '船', 'nom': '名字', 'nov': '新', 'numer': '数',
    'oper': '工作', 'opt': '选择/看', 'ord': '顺序', 'ori': '升起/开始',
    'pact': '紧/合同', 'par': '相等/准备', 'pass': '忍受/感觉', 'pat': '忍受/感觉',
    'path': '感情/疾病', 'ped': '脚', 'pod': '脚', 'pel': '推', 'puls': '推',
    'pend': '挂/称', 'pens': '挂/称', 'phon': '声音', 'plic': '折叠', 'pon': '放',
    'pos': '放', 'popul': '人民', 'port': '搬/带', 'prehend': '抓', 'prim': '第一',
    'priv': '私人', 'prob': '证明', 'put': '思考', 'quer': '问/找', 'quis': '问/找',
    'rad': '根', 'rect': '直/统治', 'reg': '直/统治', 'rupt': '破', 'scrib': '写',
    'script': '写', 'sec': '跟随', 'sequ': '跟随', 'sect': '切', 'sed': '坐',
    'sess': '坐', 'sens': '感觉', 'sent': '感觉', 'serv': '服务/保存',
    'simil': '相似', 'sist': '站', 'sol': '太阳/单独', 'solv': '松开/解决',
    'solut': '松开/解决', 'son': '声音', 'spec': '看', 'spect': '看', 'spir': '呼吸',
    'sta': '站', 'stat': '站/状态', 'strict': '拉紧', 'struct': '建造',
    'sum': '拿/取', 'sumpt': '拿/取', 'tact': '接触', 'tain': '握持', 'ten': '握持',
    'techn': '技术', 'tele': '远', 'temp': '时间', 'tend': '伸/拉', 'tens': '伸/拉',
    'term': '结束/界限', 'terr': '地', 'test': '证明', 'text': '编织',
    'therm': '热', 'tort': '扭', 'tract': '拉', 'trib': '给/分配', 'trud': '推',
    'trus': '推', 'turb': '搅动', 'uni': '一', 'urb': '城市', 'vac': '空',
    'vad': '走', 'vas': '走', 'val': '价值/强', 'ven': '来', 'vent': '来',
    'ver': '真', 'verb': '词', 'vert': '转', 'vers': '转', 'vid': '看', 'vis': '看',
    'vinc': '征服', 'viv': '活', 'voc': '声音/叫', 'vol': '意愿', 'volv': '滚/转',
    'volut': '滚/转', 'verg': '转/倾向', 'ultim': '最后', 'publ': '人民/公众',
    'press': '压', 'rod': '咬/啃', 'ros': '咬/啃', 'viol': '暴力/侵犯', 'fut': '打/击',
    'mun': '公共/服务', 'sign': '标记/符号', 'dead': '死', 'nerv': '神经/勇气',
    'troup': '团体', 'fount': '泉/源', 'spher': '球',
}

COMMON = {
    'north': '北', 'south': '南', 'east': '东', 'west': '西', 'base': '垒/基础',
    'ball': '球', 'over': '越过', 'come': '来', 'under': '在下', 'stand': '站',
    'black': '黑', 'board': '板', 'sun': '太阳', 'flower': '花', 'book': '书',
    'shop': '店', 'work': '工作', 'day': '日', 'time': '时间', 'light': '光',
    'house': '房子', 'home': '家', 'land': '土地', 'water': '水', 'fire': '火',
    'hand': '手', 'head': '头', 'back': '后/背', 'ground': '地', 'sea': '海',
    'way': '路', 'room': '房间', 'door': '门', 'wall': '墙', 'road': '路',
    'function': '功能', 'form': '形状', 'press': '压', 'strict': '拉紧',
}
COMMON_WORDS = set(COMMON) | POOL_SET

# A few hand-built sound/spelling hooks; the user explicitly allows invented
# mnemonic content, as long as it is tied to the word's sound or spelling.
MNEM_OVERRIDE = {
    'foam': (
        'fo 像“浮”，am 像“沫”：水面先浮起一层白，再堆成沫；读到 foam 先想“浮起来的沫”',
        'fo 读起来像“浮”，am 收在“沫”的尾音里；f 像立起的白浪，o 像圆泡，a 像泡炸开的口，m 像两团连着的沫。想象水面先浮起一层白，再堆成沫；读到 foam，先想“浮起来的沫”。'
    ),
    'cash': (
        'ca 像抽屉“咔”一声，sh 像钞票“唰”地抽出',
        'ca 像抽屉被拉开时“咔”的一下，sh 像钞票从夹子里“唰”地抽出；一叠现金在抽屉里，纸边还带着油墨味。'
    ),
    'refute': (
        '拆词：re（回） + fut（打/击）；把话打回去 → 反驳、驳斥',
        '拆词：re（回） + fut（打/击）。把对方的话“打回去” → 反驳、驳斥；fut 就是打/击。'
    ),
    'weird': (
        'weird 听起来像“威尔德”：威尔德是个怪人，反穿外套、两只鞋不同色',
        'weird 听起来像“威尔德”。想象威尔德反穿外套、两只鞋不同色，走路还哼怪调；读到 weird，先想这个怪人。'
    ),
    'sum': (
        'su 像“数”，m 像把数字收成一堆',
        'su 听着像“数”，m 像把散开的数字往中间一收；硬币推成一摞，最后一枚压在顶上，就是 sum。'
    ),
}


def clean_senses(tr):
    if not tr:
        return ''
    # first non-empty line, strip POS markers and bracket labels
    for line in str(tr).replace('\r', '\n').split('\n'):
        line = line.strip()
        if not line:
            continue
        line = re.sub(r'^\[[^\]]+\]\s*', '', line)
        while re.match(r'^[a-zA-Z.]+\.\s*', line):
            line = re.sub(r'^[a-zA-Z.]+\.\s*', '', line)
        line = re.sub(r'^【[^】]+】\s*', '', line)
        parts = [p.strip() for p in re.split(r'[，,、;；]', line) if p.strip()]
        parts = [p for p in parts if p and not p.startswith('[')]
        if parts:
            out = '、'.join(parts[:2])
            return out[:18]
    return ''


def strip_prefix(w):
    # longest prefix first; keep at least 3 letters for the stem
    for p in sorted(PREFIX, key=len, reverse=True):
        if w.startswith(p) and len(w) - len(p) >= 3:
            return p, w[len(p):]
    return '', w


def strip_suffix(stem):
    # longest suffix first; keep at least 3 letters for the root
    for s in sorted(SUFFIX, key=len, reverse=True):
        if stem.endswith(s) and len(stem) - len(s) >= 3:
            return stem[:-len(s)], s
    return stem, ''


def root_of(stem):
    # only accept a root at the beginning, longest first
    for r in sorted(ROOT, key=len, reverse=True):
        if stem.startswith(r):
            rest = stem[len(r):]
            # only allow an exact root, or a short connector that belongs to a suffix
            if not rest or rest in ('a', 'e', 'i', 'o', 'u', 'y', 'id', 'al', 'ic', 'il', 'it', 'ent', 'ant', 'ion', 'ive', 'ous', 'ate', 'ure', 'ary', 'ory'):
                return r, rest
    return '', ''


def word_gloss(w):
    if w in COMMON:
        return COMMON[w]
    e = IDX.get(w)
    if e:
        z = clean_senses(e[2])
        return z.split('、')[0][:5] if z else ''
    return ''


def compound_split(w):
    best = None
    for i in range(3, len(w) - 2):
        a, b = w[:i], w[i:]
        if a in COMMON and b in COMMON:
            ga, gb = word_gloss(a), word_gloss(b)
            if not ga or not gb:
                continue
            score = len(a) + len(b)
            if best is None or score > best[0]:
                best = (score, a, b)
    return best


def prefix_word(w):
    p, stem = strip_prefix(w)
    if p and stem in COMMON and len(stem) >= 3:
        return p, stem
    return '', ''


def parse_word(w):
    """Return (prefix, root, suffix) using the suffix that actually exposes a root."""
    # first try a root that starts the word (deadly, troupe, nerve, fountain)
    for suf0 in [''] + sorted(SUFFIX, key=len, reverse=True):
        if suf0:
            if not (w.endswith(suf0) and len(w) - len(suf0) >= 3):
                continue
            stem0 = w[:-len(suf0)]
        else:
            stem0 = w
        r0, _ = root_of(stem0)
        if r0 and len(r0) >= 4:
            return '', r0, suf0
    p, s1 = strip_prefix(w)
    best = None
    # try no suffix first, then suffixes from longest to shortest
    for suf in [''] + sorted(SUFFIX, key=len, reverse=True):
        if suf:
            if not (s1.endswith(suf) and len(s1) - len(suf) >= 3):
                continue
            stem = s1[:-len(suf)]
        else:
            stem = s1
        r, residue = root_of(stem)
        if r:
            score = len(r) * 2 + len(suf)
            if best is None or score > best[0]:
                best = (score, p, r, suf)
    if best and best[1] and best[3] and len(best[2]) < 3:
        return ('', '', '')
    return best[1:] if best else ('', '', '')


def all_senses(tr):
    if not tr:
        return []
    out = []
    for line in str(tr).replace('\r', '\n').split('\n'):
        line = line.strip()
        if not line:
            continue
        line = re.sub(r'^\[[^\]]+\]\s*', '', line)
        while re.match(r'^[a-zA-Z.]+\.\s*', line):
            line = re.sub(r'^[a-zA-Z.]+\.\s*', '', line)
        line = re.sub(r'^【[^】]+】\s*', '', line)
        for p in re.split(r'[，,、;；]', line):
            p = p.strip()
            if p and not p.startswith('['):
                out.append(p)
    seen = []
    for x in out:
        if x not in seen:
            seen.append(x)
    return seen


def pgloss(p, r):
    """Choose the context-appropriate meaning of an ambiguous prefix."""
    if p == 'cor' and r in ('rod', 'ros'):
        return '加强'
    if p in ('im', 'in', 'il', 'ir'):
        inward = {'press', 'spir', 'ject', 'port', 'clud', 'clus', 'duc', 'duct',
                  'flect', 'flex', 'scrib', 'script', 'tend', 'tens', 'volv', 'volut',
                  'sert', 'sist', 'habit', 'hibit', 'still', 'plant', 'graft', 'dense',
                  'tense', 'dulge', 'corp', 'grat'}
        return '向内' if r in inward else '不'
    return PREFIX[p].split('/')[0]


def spelling_short(w, meaning):
    first, last = w[:1], w[-1:]
    doubles = re.findall(r'(.)\1', w)
    tag = ('，双 ' + doubles[0]) if doubles else ''
    if len(w) <= 3:
        return '拼写：%s｜%s = %s' % ('-'.join(list(w)), w, meaning)
    return '拼写：%s…%s%s｜%s = %s' % (first, last, tag, w, meaning)


def spelling_story(w, meaning):
    if len(w) <= 3:
        chunks = [w[:1], w[1:]]
    elif len(w) <= 6:
        chunks = [w[:2], w[2:]]
    elif len(w) <= 9:
        chunks = [w[:2], w[2:-2], w[-2:]]
    else:
        chunks = [w[:2], w[2:4], w[-2:]]
    chunks = [c for c in chunks if c]
    desc = []
    for c in chunks:
        letter = c[0]
        desc.append('%s（%s 像%s）' % (c, letter, LETTER_IMAGE.get(letter, '一个记号')))
    short = '拆拼：%s：%s' % (' + '.join(chunks), '，'.join(desc[:2]))
    full = '拆拼：%s。%s；把“%s”挂在这个拼写画面上，读到 %s 时先想 %s。' % (
        ' + '.join(chunks), '，'.join(desc), meaning, w, chunks[0])
    return short, full


def build_hook(w, e):
    meaning = clean_senses(e[2] if len(e) > 2 else '')
    if not meaning:
        meaning = '这个词'
    if w in MNEM_OVERRIDE:
        return MNEM_OVERRIDE[w]

    # 1. prefix + root + suffix (the highest-value, most transparent pattern)
    p, r, suf = parse_word(w)
    if r and (p or suf or len(r) >= 4):
        parts = []
        if p:
            parts.append('%s（%s）' % (p, pgloss(p, r)))
        parts.append('%s（%s）' % (r, ROOT[r]))
        if suf:
            parts.append('-%s（%s）' % (suf, SUFFIX[suf]))
        short = '拆词：%s → %s' % (' + '.join(parts), meaning)
        bridge = ''
        if p:
            bridge += pgloss(p, r)
        bridge += ROOT[r]
        if suf:
            bridge += '，构成' + SUFFIX[suf].split('，')[0]
        full = '拆词：%s。%s → %s；看到 %s 先抓 %s“%s”。' % (
            ' + '.join(parts), bridge, meaning, w, r, ROOT[r])
        return short, full

    # 2. prefix + a familiar standalone word
    p, stem = prefix_word(w)
    if p:
        short = '拆开记：%s（%s）+ %s（%s）→ %s' % (
            p, pgloss(p, ''), stem, word_gloss(stem), meaning)
        full = short + '；两截意思一合，就是“%s”。' % meaning
        return short, full

    # 3. compound split (north + east)
    sp = compound_split(w)
    if sp:
        _, a, b = sp
        short = '拆开记：%s（%s）+ %s（%s）→ %s' % (
            a, word_gloss(a), b, word_gloss(b), meaning)
        full = short + '；把两截画面拼在一起记。'
        return short, full

    # 4. a concrete image only when it is genuinely tied to the sense
    sc = scene_hook(w, e, meaning)
    if sc:
        return sc


    # 5. fallback: the word's own example context, not a shared template
    zh = ''
    try:
        if len(e) > 8 and e[8] and len(e[8]) > 1:
            zh = str(e[8][1]).strip()
    except Exception:
        zh = ''
    zh = re.sub(r'\s+', ' ', zh)
    if zh:
        if len(zh) > 110:
            cut = max(zh.rfind('。'), zh.rfind('；'), zh.rfind('，'))
            zh = zh[:cut+1] if cut >= 40 else zh[:110] + '…'
        short = '画面：' + zh
        return short, short


def family(w, r):
    if not r:
        return ''
    hits = []
    for x in POOL:
        if x == w or len(x) < 3:
            continue
        # avoid roots that are too short / accidental; only startswith or after a prefix
        if x.startswith(r) or any(x.startswith(p + r) for p in PREFIX):
            hits.append(x)
    hits = sorted(set(hits), key=lambda x: (len(x), x))[:4]
    return '、'.join(hits[:3])


def main():
    out = {}
    stats = {'compound': 0, 'prefixword': 0, 'root': 0, 'scene': 0, 'skip': 0}
    for w in POOL:
        e = IDX.get(w)
        if not e:
            continue
        hook = build_hook(w, e)
        if not hook:
            stats['skip'] = stats.get('skip', 0) + 1
            continue
        short, full = hook
        if short.startswith('拆开记'): stats['compound'] += 1
        elif short.startswith('拆词'): stats['root'] += 1
        else: stats['scene'] += 1
        out[w] = [short, full]
    with open(os.path.join(BASE, 'mnem.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    print('words', len(out), stats, 'bytes', os.path.getsize(os.path.join(BASE, 'mnem.json')))
    for w in ['restrict', 'impression', 'converge', 'malfunction', 'northeast', 'ultimate', 'durable', 'publicity', 'perspiration', 'hawk', 'shape', 'weed', 'baseball', 'contribution', 'wield']:
        print(w, '::', out.get(w))


if __name__ == '__main__':
    main()
