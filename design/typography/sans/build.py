from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.agl import UV2AGL
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from draw import shapes as originals, advances as widths, move
import pathops,sys
from spacing import spacing
import os
os.chdir(Path(__file__).parent)
style=sys.argv[1] if len(sys.argv)>1 else 'Regular'
weight,gain={'Regular':(400,0),'Medium':(500,3),'Semibold':(600,6)}[style]
shapes={}
advances={}
for c,g in originals.items():
    # Offset the original contour and optically restore the cap and x-height.
    if gain:
        thickness=gain if c not in '¹²³⁰⁴⁵⁶⁷⁸⁹½¼¾®©™№℠' else gain*.55
        stroke=move(g)
        stroke.stroke(thickness,pathops.LineCap.BUTT_CAP,pathops.LineJoin.MITER_JOIN,2.25)
        stroke.convertConicsToQuads(.035)
        g=pathops.op(g,stroke,pathops.PathOp.UNION)
        x,y,X,Y=originals[c].bounds
        height=Y-y
        sy=height/(height+thickness) if height>=80 else 1
        g=move(g,0,(1-sy)*(Y+y)/2,1,sy)
    shift=0 if c.endswith('.tab') or c=='zero.slash' else gain*.16
    shapes[c]=move(g,shift)
    advances[c]=widths[c]+2*shift
shapes[' ']=shapes['\xa0']=None
advances[' ']=advances['\xa0']=49
def name(c):
    return UV2AGL.get(ord(c),f'uni{ord(c):04X}') if len(c)==1 else name(c[0])+'.tab' if c.endswith('.tab') else c
glyphs={name(c):p.transform(10,0,0,-10,0,1460) if p else None for c,p in shapes.items()}
metrics={name(c):(round(w*10),round(glyphs[name(c)].bounds[0]) if glyphs[name(c)] else 0) for c,w in advances.items()}
family='Otherworld Sans'
ps='OtherworldSans-'+style
version='0.101'
features='languagesystem DFLT dflt; languagesystem latn dflt;\n'
digits=' '.join(name(i) for i in '0123456789')
tabs=' '.join(name(str(i))+'.tab' for i in range(10))
features+=f"""
feature ss01 {{ featureNames {{ name "Single-storey a"; }}; sub a by a.single; }} ss01;
feature tnum {{ sub [{digits}] by [{tabs}]; }} tnum;
feature zero {{ sub zero by zero.slash; sub zero.tab by zero.slash; }} zero;
"""
features+=spacing(name,shapes,advances)
for ttf in [False,True]:
    fb=FontBuilder(2000,isTTF=ttf)
    fb.setupGlyphOrder(['.notdef']+[g for g in glyphs if g!='.notdef'])
    fb.setupCharacterMap({ord(c):name(c) for c in shapes if len(c)==1})
    if ttf:
        outlines={}
        for g,p in glyphs.items():
            pen=TTGlyphPen(None)
            if p:p.draw(Cu2QuPen(pen,1,reverse_direction=False))
            outlines[g]=pen.glyph()
        fb.setupGlyf(outlines)
    else:
        outlines={}
        for g,p in glyphs.items():
            pen=T2CharStringPen(metrics[g][0],None)
            if p:p.draw(ReverseContourPen(pen))
            outlines[g]=pen.getCharString()
        fb.setupCFF(ps,dict(FullName=family+' '+style,FamilyName=family,Weight=style,version=version),outlines,{})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1890,descent=-510,lineGap=0)
    fb.setupNameTable(dict(familyName=family if weight==400 else family+' '+style,styleName='Regular',typographicFamily=family,typographicSubfamily=style,uniqueFontIdentifier=ps+'-'+version,
       fullName=family+' '+style,psName=ps,version='Version '+version,
       description='An upright humanist sans drawn for Otherworld interfaces.',
       licenseDescription='Private development build for Otherworld. All rights reserved.'))
    fb.setupOS2(sTypoAscender=1890,sTypoDescender=-510,sTypoLineGap=0,
        usWeightClass=weight,usWinAscent=2000,usWinDescent=580,fsSelection=192,version=4,sCapHeight=1420,sxHeight=1020,
        yStrikeoutPosition=530,yStrikeoutSize=75)
    fb.setupPost(underlinePosition=-190,underlineThickness=75)
    fb.setupMaxp()
    fb.font['head'].fontRevision=float(version)
    addOpenTypeFeaturesFromString(fb.font,features)
    fb.save('fonts/'+ps+('.ttf' if ttf else '.otf'))
    if ttf:
        fb.font.flavor='woff2'
        fb.save('fonts/'+ps+'.woff2')
print(len(glyphs),'glyphs')
