from itertools import product
from draw import bases

from fontTools.pens.basePen import BasePen
from math import ceil

class Profile(BasePen):
    def __init__(self,p):
        super().__init__(None)
        self.rows={}
        p.draw(self)
    def _moveTo(self,v):self.start=self.prev=v
    def _lineTo(self,v):
        (x,y),(X,Y)=self.prev,v
        steps=1+ceil(max(abs(y-Y),abs(x-X)))
        for i in range(steps+1):
            t=i/steps
            row=round(y+(Y-y)*t)
            z=x+(X-x)*t
            a,b=self.rows.get(row,(1e4,-1e4))
            self.rows[row]=min(z,a),max(z,b)
        self.prev=v
    def _closePath(self):self._lineTo(self.start)
    def _curveToOne(self,a,b,c):
        p=self.prev
        for i in range(1,19):
            t=i/18
            s=1-t
            self._lineTo(tuple(s**3*w+3*s*s*t*x+3*s*t*t*y+t**3*z for w,x,y,z in zip(p,a,b,c)))

def spacing(name,shapes,advances):
    pairs={}
    def setpair(a,b,n):
        for l,r in product(a,b):pairs[l,r]=n
    bowls='acegoq'
    setpair('AT','A',-11)
    setpair('A','A',2)
    setpair('A','VY',-14); setpair('VY','A',-14)
    setpair('A','W',-9); setpair('W','A',-9)
    setpair('A','T',-12); setpair('L','T',-14)
    setpair('L','YV',-15); setpair('L','W',-9)
    setpair('L','CGOQ',-5); setpair('L','vwy',-8)
    setpair('A','vwy',-5);setpair('A','CGOQ',-4)
    setpair('TVWY','CGOQ',-4);setpair('DOQ','AYXTV',-4)
    setpair('T',bowls,-14);setpair('T','mnrspuvwyz',-10)
    setpair('Y',bowls,-13);setpair('Y','mnrspuvwyz',-8)
    setpair('V',bowls,-8);setpair('W',bowls,-6)
    setpair('VF','urm',-4);setpair('PF','A',-8)
    setpair('F',bowls,-5);setpair('KX','CGOQ',-6)
    setpair('KX','eocq',-6); setpair('K','vwy',-5)
    setpair('rvwy',bowls,-3);setpair('k','eocq',-5);setpair('oec','vwy',-3)
    setpair('PFTVWY','.,',-15);setpair('.,','YVTW',-14)
    setpair('ryvw','.,',-7);setpair('.,','yvw',-6)
    setpair('“‘','A',-10);setpair('A','”’',-10)
    setpair('T','-',-9);setpair('T','J',-12)
    setpair('O','t',-3);setpair('t','h',-2)
    setpair('ft','”’',4);setpair('’','aes',-5)
    setpair('a','y',-2);setpair('L','u',-2)
    setpair('r','vwy',2);setpair('f','i',1)
    setpair('7','4',-6);setpair('7',',.',-10)
    setpair('1','1',-3)
    # Compute a lower bound on clearance from the actual outlines of each
    # weight. In particular, never copy negative kerning across a tall accent.
    chars=[c for c in shapes if shapes[c] and c!='.notdef']
    profiles={c:Profile(shapes[c]).rows for c in chars}
    edges={c:(shapes[c].bounds[0],advances[c]-shapes[c].bounds[2]) for c in chars}
    records=[]
    for a,b in product(chars,repeat=2):
        A,B=bases.get(a,a),bases.get(b,b)
        n=pairs.get((A,B),0)
        if edges[a][1]+edges[b][0]+n<5:
            aa,bb=profiles[a],profiles[b]
            common=aa.keys() & bb.keys()
            if common:
                nearest=min(bb[y][0]-aa[y][1] for y in common)+advances[a]
                n=max(n,ceil(5-nearest))
        if n:records.append(f'pos {name(a)} {name(b)} {n*10};')
    return 'feature kern {\n'+'\n'.join(records)+'\n} kern;'
