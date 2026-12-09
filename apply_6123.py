# -*- coding: utf-8 -*-
import io,os,shutil
def rd(p): return io.open(p,encoding='utf-8').read()
def wr(p,s): io.open(p,'w',encoding='utf-8').write(s)

# 版本号 105 / 6.11.23
p='apk/AndroidManifest.xml'; s=rd(p)
s=s.replace('android:versionCode="104"','android:versionCode="105"').replace('android:versionName="6.11.22"','android:versionName="6.11.23"'); wr(p,s)
p='apk/build_apk.sh'; s=rd(p)
s=s.replace('VERSION_CODE:-104','VERSION_CODE:-105').replace('VERSION_NAME:-6.11.22','VERSION_NAME:-6.11.23'); wr(p,s)

# part1：删速率样式
p='src/part1_head.html'; s=rd(p)
a=s.index('.fh-rate{'); b=s.index('/* 复习：两种方式 */')
wr(p,s[:a]+s[b:])

# part4：删速率统计、按钮、tsec
p='src/part4_feed.js.html'; s=rd(p)
s=s.replace("  if(!f.tsec||typeof f.tsec!=='object') f.tsec={};\n",'')
s=s.replace("  if(typeof f.lastAct!=='number') f.lastAct=0;\n",'')
s=s.replace("  actTick();\n",'',1)
a=s.index('/* ---------- 速率 ---------- */'); b=s.index('/* ---------- 页面 ---------- */')
s=s[:a]+s[b:]
rate_chunk=("    '<div class=\"fh-rate\" data-act=\"rate\" title=\"查看刷词速率\">'+\n"
"      '<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"12\" cy=\"12\" r=\"8.6\"/><path d=\"M12 7.4V12l3.2 1.9\"/></svg><span>速率</span>'+\n"
"    '</div>'+\n")
assert rate_chunk in s
s=s.replace(rate_chunk,'')
wr(p,s)

# part5
p='src/part5_app.js.html'; s=rd(p)

a=s.index('function scanBuild(){')
b=s.index('/* 从复习页进入「刷词复习」')
new_scan='''function scanBuild(){
  const f=flow(), need=scanSize(), out=[], seen={};
  function usable(w){
    if(!w||seen[w]) return false;
    if(isNumWord(w)||!getEntry(w)) return false;
    if(!f.ms[w]) return false;                 /* 复习只过已经掌握的词 */
    if(f.ban[w]&&f.ban[w]>Date.now()) return false;
    return true;
  }
  function take(w){ if(usable(w)){ seen[w]=1; out.push(w); return true; } return false; }

  /* 复习词池＝已掌握的词；到期最早（最久没复习）的先来，再按上次出现的张数排 */
  const cand=[];
  for(const w in f.ms){
    if(!usable(w)) continue;
    const s=f.sched[w]||{};
    cand.push([w,Number(s.dueCard)||0,Number(s.lastCard)||0]);
  }
  cand.sort(function(a,b){ return a[1]-b[1] || a[2]-b[2]; });
  for(let i=0;i<cand.length && out.length<need;i++) take(cand[i][0]);

  /* 每一组打乱顺序：同一批词每次落点不同，防止靠位置硬记 */
  for(let i=out.length-1;i>0;i--){
    const j=Math.floor(Math.random()*(i+1));
    const tmp=out[i]; out[i]=out[j]; out[j]=tmp;
  }

  f.scanGroup=out; f.scanKnow={}; f.scanOpen=null; f.scanN=out.length;
  save(true);
  return out;
}

'''
s=s[:a]+new_scan+s[b:]

a=s.index('/* 从复习页进入「刷词复习」')
b=s.index("  goTab('feed');\n}",a)+len("  goTab('feed');\n}")
new_head='''/* 把底部高亮挪到「复习」，页面仍用刷词的卡片引擎（S.tab 保持 feed） */
function hlTab(t){
  document.querySelectorAll('#tabbar .tab').forEach(function(el){
    el.classList.toggle('on', el.dataset.tab===t);
  });
  const bg=document.getElementById('bgflow');
  if(bg) bg.style.display=(t==='feed'?'':'none');
}
/* 从复习页进入「刷词复习」：留在复习界面，一张卡一张卡过已掌握的词 */
function startFeedReview(){
  const f=flow();
  const pool=Object.keys(f.ms||{}).filter(function(w){ return getEntry(w)&&!isNumWord(w); });
  if(!pool.length){ toast('还没有已掌握的词 · 先去刷词'); return; }
  S.review=1;
  FEED.reviewSeen=[]; FEED.cur=null; FEED.chain=[]; FEED.relTag='';
  FEED.revealed=false; FEED.pending=0; FEED.mastered=null; FEED.busy=false;
  goTab('feed');
  hlTab('scan');
}
/* 退出复习：复习状态和卡片全清掉，刷词页回到正常出词 */
function stopReview(){
  if(!S.review) return false;
  S.review=0;
  FEED.reviewSeen=[]; FEED.cur=null; FEED.chain=[]; FEED.relTag='';
  FEED.revealed=false; FEED.pending=0; FEED.mastered=null; FEED.busy=false;
  return true;
}'''
s=s[:a]+new_head+s[b:]

a=s.index('/* 换下一组：认识的、不认识的都丢回排期，隔几组再回来 */')
b=s.index('function scanNext(){')
new_commit='''/* 换下一组：认识的＝还记得（抽查间隔拉长），没点的＝不认识（退回刷词池） */
function commitScan(){
  const f=flow(), g=(f.scanGroup||[]).slice(), know=f.scanKnow||{};
  if(!g.length) return {known:0,unknown:0};
  let known=0;
  g.forEach(function(w){
    const v=know[w]?1:-1;
    if(v===1) known++;
    applyRate(w,v,{});
    purgeWord(w);
  });
  f.scanG=(Number(f.scanG)||0)+1;
  f.scanGroup=[]; f.scanKnow={}; f.scanOpen=null;
  save(true);
  return {known:known,unknown:g.length-known};
}

'''
s=s[:a]+new_commit+s[b:]

s=s.replace("""'<div class="ptcount"><b id="scMarked">'+n+'</b> / '+total+' 已点'+
        '<div class="ptrest">点一下＝认识 · 再点＝取消 · 长按看词卡</div></div>'+""",
"""'<div class="ptcount"><b id="scMarked">'+n+'</b> / '+total+' 还记得'+
        '<div class="ptrest">复习池 '+Object.keys(f.ms||{}).length+' 词 · 点一下＝还记得 · 再点＝取消 · 长按看词卡</div></div>'+""")
s=s.replace("""h+='<div class="ptempty">暂时没有到期的复习词。</div>';""",
"""h+='<div class="ptempty">复习池里还没有已掌握的词 · 先去刷词掌握一些再来复习。</div>';""")

old_tab="""    const t=tab.dataset.tab;
    /* 从复习（刷词复习）回刷词：直接回到正常出词 */
    if(t==='scan'&&S.review) S.review=0;
    if(t==='feed'&&S.review){ S.review=0; FEED.reviewSeen=[]; FEED.cur=null; FEED.revealed=false; }
    goTab(t); return;"""
new_tab="""    const t=tab.dataset.tab;
    stopReview();            /* 点任何底部 tab 都退出复习，回到正常刷词 */
    goTab(t); return;"""
assert old_tab in s; s=s.replace(old_tab,new_tab)

s=s.replace("    case 'rate': openRateSheet(); break;\n",'')

old_b="    if(S.sheet){ closeSheet(); return true; }\n"
assert s.count(old_b)>=1
s=s.replace(old_b,old_b+"    /* 刷词复习里按返回：先退出复习，回到复习页 */\n    if(S.review){ stopReview(); goTab('scan'); return true; }\n",1)

wr(p,s)

if os.path.isdir('patch'): shutil.rmtree('patch')
print('patched ok')
