# -*- coding: utf-8 -*-
import io,os,glob,subprocess
parts=sorted(glob.glob('patch/*.txt'))
data=b''.join(io.open(p,'rb').read() for p in parts)
io.open('src_patch.diff','wb').write(data)
subprocess.check_call(['git','apply','--whitespace=nowarn','src_patch.diff'])
for p in parts: os.remove(p)
os.rmdir('patch')
os.remove('src_patch.diff')
if os.path.exists('build-note.txt'): os.remove('build-note.txt')
print('patched ok')
