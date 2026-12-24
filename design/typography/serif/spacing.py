"""Display spacing, grouped by shoulder and diagonal. Keep a safety margin at
overhanging terminals, including accents taller than their base letters."""
from letters import bases, shapes, advances
from fontTools.pens.basePen import BasePen
from math import ceil,floor
from itertools import product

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

def spacing(name):
    pairs={}
    def kern(l,r,n):
        for a,b in product(l,r):pairs[a,b]=n
    low='acegdoqs'
    kern('T',low,-17);kern('T','mnpruvwxyz',-14);kern('T','i',-3)
    kern('F',low,-9);kern('F','ru',-6);kern('F','A',-14)
    kern('P',low,-6);kern('P','A',-13)
    kern('KX','CGOQ',-7);kern('KX','eocq',-6);kern('K','vwy',-9)
    kern('VY',low,-13);kern('Y',low,-17);kern('VY','mnpur',-9)
    kern('W',low,-9);kern('W','mnpur',-5)
    kern('VWYT','CGOQ',-5);kern('CGOQ','AVWXYT',-5)
    kern('AVW','A',-13);kern('TA','A',-10);kern('A','A',1)
    kern('Y','A',-17);kern('A','TVWY',-13);kern('A','CGOQ',-4)
    kern('A','vwy',-6);kern('L','TVWY',-17);kern('L','CGOQ',-6)
    kern('L','vwyu',-4);kern('R','TVWY',-5)
    kern('O','t',-4);kern('t','h',-3);kern('o','r',-3)
    kern('MNH','aoe',-2);kern('OQ','.,',-5)
    kern('VWYTPF','.,',-19);kern('vwry','.,',-9)
    kern('.,','YTVW',-18);kern('.,','vwy',-9)
    kern('rvwy',low,-4);kern('coe','vwy',-3)
    kern('k','ceoq',-6);kern('k','a',-2);kern('r','t',-2)
    kern('r','vw',1);kern('f','oea',-1)
    kern('f','!?)”’"\'',18);kern('A','”’',-12);kern('“‘','A',-12)
    kern('1','0',-3);kern('7','4',-12);kern('7','.,',-14)
    kern('1','1',-5);kern('0','1',-4);kern('1','7',-5)
    kern('T','-',-15);kern('YVW','-',-10)
    # Plane of the foot matters as much as the apex in all-cap settings.
    kern('R','A',5);kern('R','JX',3)
    kern('A','V',-27);kern('V','A',-27)
    kern('A','W',-22);kern('W','A',-22)
    kern('A','Y',-24);kern('Y','A',-24)
    kern('A','T',-27);kern('T','A',-27)
    kern('VWTY','VWTY',4)
    kern('L','VWTY',-21)
    kern('T','a',-19);kern('T','eo',-20)
    kern('Y','aoe',-19);kern('W','aoe',-12)
    kern('F','A',-18);kern('P','A',-17)
    kern('J','A',-4);kern('A','U',-5)
    kern('O','A',-6);kern('A','O',-6)
    kern('T','y',-17); kern('V','o',-15)
    kern('L','u',-9); kern('W','a',-14)
    kern('A','.,',4); kern('O','’',-4)
    kern('r','a',-3); kern('vwy','a',-5)
    kern('T','.,',-20); kern('vwy','’',1)
    kern('T','h',-1); kern('r','s',-2)
    kern('P','eoa',-8)
    kern('aegocns','’',-6);kern('t','’',-8);kern('’','rsn',-7);kern('’','aeoc',-9)
    kern('HINM','IJ',2)
    kern('I','HMN',2)
    kern('W','h',-3);kern('L','O',-10);kern('A','Y',-27)
    kern('Q','U',-4);kern('’','t',2)
    kern('’','t',3);kern('₹','4',-4)
    kern('w','a',-7)
    kern('L','i',-2)
    kern(['ff','f'],'vyw',4)
    chars=[c for c,p in shapes.items() if p and c not in ('.notdef','Otherworld')]
    edges={c:(shapes[c].bounds[0],advances[c]-shapes[c].bounds[2]) for c in chars}
    profiles={c:Profile(shapes[c]).rows for c in chars}
    def limit(a,b):
        aa,bb=profiles[a],profiles[b]
        common=aa.keys() & bb.keys()
        if not common:return -100
        gap=min(bb[y][0]-aa[y][1] for y in common)+advances[a]
        return ceil(3-gap)
    records=[]
    for a,b in product(chars,chars):
        A,B=bases.get(a,a),bases.get(b,b)
        n=pairs.get((A,B),0)
        # Test ligatures as units, including their true outer overhangs.
        overhang = a in ('ff','f.short','ff.short','f') and B in ('i','b','f','h','k','l','t','j')
        if not n and not overhang and edges[a][1]+edges[b][0]>=3:continue
        n=max(n,limit(a,b))
        if overhang:
            n=max(n,limit(a,b)+6)
        if a=='Q.short' and b=='j': n=max(n,6)
        if n:records.append(f'pos {name(a)} {name(b)} {n*10};')
    print(len(records),'positioned pairs')
    return 'feature kern {\n'+'\n'.join(records)+'\n} kern;'
