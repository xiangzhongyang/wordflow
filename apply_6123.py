# -*- coding: utf-8 -*-
import io,os,glob,subprocess
data=b''.join(io.open(p,'rb').read() for p in sorted(glob.glob('patch/*.txt')))
io.open('src_patch.diff','wb').write(data)
subprocess.check_call(['git','apply','--whitespace=nowarn','src_patch.diff'])
for p in sorted(glob.glob('patch/*.txt')): os.remove(p)
os.rmdir('patch')
os.remove('src_patch.diff')
print('patched ok')
