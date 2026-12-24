from prepare import *
import os
paths=['PROTOCOL.md','src/prepare.py','src/generate.py','src/dev.py','src/solver.cpp','src/plan.py','src/freeze.py','work/split.json','work/forecast.json']
def hashes():
 return ''.join(H((root/p).read_bytes())+'  '+p+'\n' for p in paths)
def check():
 assert (root/'LOCK.sha256').read_text()==hashes()
 assert H((D/'split.json').read_bytes())=='d4cee0217b15f00f4a34e2a49914d662c417ba5c0db9e3ecf02f79eb07d456c5'
def create():
 assert not list(D.glob('test_*'))
 with (root/'LOCK.sha256').open('x') as f:f.write(hashes())
 check()
 print('locked',H((root/'LOCK.sha256').read_bytes()))
if __name__=='__main__':create()
