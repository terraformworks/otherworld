"""Intersect actual shaped outlines for pairs whose bounding boxes overlap."""
import sys
from itertools import product
from pathlib import Path
from fontTools.ttLib import TTFont
import pathops
import uharfbuzz as hb

def test(path, alt=False):
    font=TTFont(path)
    face=hb.Font(hb.Face(path.read_bytes()))
    order=font.getGlyphOrder()
    glyphs=font.getGlyphSet()
    paths={}
    for name in order:
        p=pathops.Path()
        glyphs[name].draw(p.getPen())
        paths[name]=p
    chars=[chr(n) for n in font.getBestCmap() if n not in (32,160,173)]


    count=0
    left=[]
    for a,b in product(chars,repeat=2):
        if alt and not any(c in '0123456789a' for c in (a,b)):continue
        count+=1
        buf=hb.Buffer()
        buf.add_str(a+b)
        buf.guess_segment_properties()
        hb.shape(face,buf,dict(ss01=alt,tnum=alt,zero=alt))
        if len(buf.glyph_infos)!=2:continue
        one,two=(paths[order[g.codepoint]] for g in buf.glyph_infos)
        adv=buf.glyph_positions[0].x_advance
        if one.bounds[2]<=adv+two.bounds[0]:continue
        overlap=pathops.op(one,two.transform(1,0,0,1,adv,0),pathops.PathOp.INTERSECTION)
        if abs(overlap.area)>1:left.append(a+b)
    print(path.name,'alternate' if alt else 'default',count,'combinations,',len(left),'overlaps',left[:35])
    return left

if __name__=='__main__':
    failed=[test(Path(f),dlig) for f in sys.argv[1:] for dlig in (False,True)]
    assert failed and not any(failed)
