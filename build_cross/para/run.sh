cd /home/claude/trench/para && python3 bake.py | grep -iv "^[A-Z][a-z]* [0-9]*$" && cd .. && python3 - <<'P'
import numpy as np
g=np.load('/tmp/para_geo.npz'); 
np.round(g['p']*16000).astype('<i2').tofile('/tmp/pp.bin'); np.round(np.clip(g['n'],-1,1)*127).astype('i1').tofile('/tmp/pn.bin'); np.round(np.clip(g['u'],0,1)*65535).astype('<u2').tofile('/tmp/pu.bin'); g['b'].astype('u1').tofile('/tmp/pb.bin'); g['w'].astype('u1').tofile('/tmp/pw.bin'); g['k'].astype('u1').tofile('/tmp/pk.bin')
P
cp para/pack.mjs _packp.mjs && node _packp.mjs | tail -1
