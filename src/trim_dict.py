"""把完整词典裁到词池范围，产出仓库用的 src/dict.json。

用法：python3 src/trim_dict.py
输入：src/dict.full.json（完整词典）+ src/pool.json（词池）
输出：src/dict.json
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))

def main():
    full = json.load(open(os.path.join(BASE, 'dict.full.json'), encoding='utf-8'))
    pool = json.load(open(os.path.join(BASE, 'pool.json'), encoding='utf-8'))['list']
    idx = {e[0].lower(): e for e in full}
    keep = [idx[w] for w in pool if w in idx]
    missing = [w for w in pool if w not in idx]
    with open(os.path.join(BASE, 'dict.json'), 'w', encoding='utf-8') as f:
        json.dump(keep, f, ensure_ascii=False, separators=(',', ':'))
    print('kept', len(keep), 'missing', len(missing),
          'bytes', os.path.getsize(os.path.join(BASE, 'dict.json')))

if __name__ == '__main__':
    main()
