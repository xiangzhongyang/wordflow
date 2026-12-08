import sys

def rep(path, old, new, count=1):
    s = open(path, encoding='utf-8').read()
    got = s.count(old)
    if got != count:
        raise SystemExit('anchor miss %s %r got %d' % (path, old[:50], got))
    open(path, 'w', encoding='utf-8').write(s.replace(old, new))

P5 = 'src/part5_app.js.html'

MIG = '''function pointMigrate(){
  const f=flow();
  if(f.pmMig) return;
  f.pmMig=1;
  const now=Date.now(), cn=Number(f.cardN)||0;
  if(!Array.isArray(f.pointMissLog)) f.pointMissLog=[];
  const missMark=function(w){
    if(!w||f.ms[w]) return;
    const s=f.sched[w]||(f.sched[w]={});
    s.seen=Math.max(1,Number(s.seen)||0);
    s.last=Math.max(Number(s.last)||0,now);
    s.okN=0; s.lv=0; s.streak=0;
    s.dueCard=Math.min(Number(s.dueCard)||cn,cn);
    s.pointMiss=(Number(s.pointMiss)||0)+1;
    f.pointMissLog.push([now,w]);
  };
  (Array.isArray(f.pointGroup)?f.pointGroup:[]).forEach(function(w){
    if(!w||(f.pointMarks&&f.pointMarks[w])) return;
    missMark(w);
  });
  (Array.isArray(f.queue)?f.queue:[]).forEach(function(w){
    const s=f.sched[w];
    if(w&&!f.ms[w]&&!isNumWord(w)&&getEntry(w)&&(!s||!s.seen)) missMark(w);
  });
  if(f.pointMissLog.length>400) f.pointMissLog.splice(0,f.pointMissLog.length-400);
  save(true);
}

/* 6.11.12: words skipped in point mode become unmastered - seen record, due now */
function markPointMiss(w){
  const f=flow(), k=String(w||'').toLowerCase();
  if(!k||f.ms[k]) return false;
  const s=sch(k), now=Date.now(), cn=Number(f.cardN)||0;
  s.seen=Math.max(1,Number(s.seen)||0);
  s.last=now;
  s.okN=0; s.lv=0; s.streak=0;
  s.dueCard=cn;                       /* due right now: the next pull can grab it */
  s.pointMiss=(Number(s.pointMiss)||0)+1;
  if(!Array.isArray(f.pointMissLog)) f.pointMissLog=[];
  f.pointMissLog.push([now,k]);
  if(f.pointMissLog.length>400) f.pointMissLog.splice(0,f.pointMissLog.length-400);
  nearSchedule(k,cn+1);
  return true;
}
'''

rep(P5, 'function commitPointGroup(){', MIG + 'function commitPointGroup(){')

rep(P5,
    '  group.forEach(function(w){ if(!f.ms[w]){ un++; left.push(w); } });',
    '  group.forEach(function(w){ if(!f.ms[w]){ un++; left.push(w); markPointMiss(w); } });')

rep(P5,
    '''function snapshotPointState(){
  const f=flow();
  return {''',
    '''function snapshotPointState(){
  const f=flow();
  const schedSnap={};
  (f.pointGroup||[]).forEach(function(w){
    schedSnap[w]=f.sched[w]?JSON.parse(JSON.stringify(f.sched[w])):null;
  });
  return {''')

rep(P5,
    '''    chain:(FEED.chain||[]).slice(),
    relTag:FEED.relTag||''
  };''',
    '''    chain:(FEED.chain||[]).slice(),
    relTag:FEED.relTag||'',
    sched:schedSnap,
    logN:(f.pointMissLog||[]).length
  };''')

rep(P5,
    '''  f.queue=(u.queue||[]).slice();
  FEED.chain=(u.chain||[]).slice();''',
    '''  f.queue=(u.queue||[]).slice();
  Object.keys(u.sched||{}).forEach(function(w){
    if(u.sched[w]) f.sched[w]=u.sched[w]; else delete f.sched[w];
  });
  if(Array.isArray(f.pointMissLog)&&u.logN!=null) f.pointMissLog.length=Math.min(f.pointMissLog.length,u.logN);
  FEED.chain=(u.chain||[]).slice();''')

rep(P5, '  FEED.cur=nextCardWord();', '  pointMigrate();\n  FEED.cur=nextCardWord();')

rep('apk/AndroidManifest.xml', 'android:versionCode="93"', 'android:versionCode="94"')
rep('apk/AndroidManifest.xml', 'android:versionName="6.11.11"', 'android:versionName="6.11.12"')
rep('apk/build_apk.sh', 'VERSION_CODE="${VERSION_CODE:-93}"', 'VERSION_CODE="${VERSION_CODE:-94}"')
rep('apk/build_apk.sh', 'VERSION_NAME="${VERSION_NAME:-6.11.11}"', 'VERSION_NAME="${VERSION_NAME:-6.11.12}"')

print('patched 6.11.12 ok')
