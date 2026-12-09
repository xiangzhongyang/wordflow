# -*- coding: utf-8 -*-
import io
U={
 'src/part1_head.html':'https://aka.doubaocdn.com/s/ETvGfrhCkD',
 'src/part2_body.html':'https://aka.doubaocdn.com/s/1M1DRl22Sn',
 'src/part4_feed.js.html':'https://aka.doubaocdn.com/s/bmXmZmB0UV',
 'src/part5_app.js.html':'https://aka.doubaocdn.com/s/eVSOMCshxD',
}
try:
    import requests
    def get(u): return requests.get(u,timeout=40).content
except Exception:
    import urllib.request
    def get(u):
        r=urllib.request.Request(u,headers={'Accept-Encoding':'identity'})
        return urllib.request.urlopen(r,timeout=40).read()
for p,u in U.items():
    io.open(p,'wb').write(get(u))
print('src patched ok')
