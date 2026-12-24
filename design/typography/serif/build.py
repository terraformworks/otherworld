from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.agl import UV2AGL
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from letters import shapes, advances, bases
from spacing import spacing
import os, sys
os.chdir(Path(__file__).parent)
shapes[' ']=shapes['\xa0']=None
advances[' ']=advances['\xa0']=44
def name(c):
    return UV2AGL.get(ord(c),f'uni{ord(c):04X}') if len(c)==1 else c
glyphs={name(c):p.transform(10,0,0,-10,0,1460) if p else None for c,p in shapes.items()}
metrics={name(c):(round(w*10),round(glyphs[name(c)].bounds[0]) if glyphs[name(c)] else 0) for c,w in advances.items()}
text='Text' in sys.argv   # python build.py Text
family='Otherworld Serif'+(' Text' if text else '')
style='Regular'
ps='OtherworldSerif'+('Text' if text else '')+'-Regular'
version='0.200'
features='languagesystem DFLT dflt; languagesystem latn dflt;\n'
features+='feature ss01 { featureNames { name "Original Otherworld wordmark"; }; sub O t h e r w o r l d by Otherworld; } ss01;\n'
features+="feature liga { sub f f i by ffi; sub f f l by ffl; sub f f by ff; sub f i by fi; sub f l by fl; } liga;\n"
def follow(letters):
    return ' '.join(name(c) for c in shapes if bases.get(c,c) in list(letters))
features+=f"""
feature dlig {{ sub t t by tt; sub f t by ft; }} dlig;
feature calt {{
    sub Q' [{follow('jyg')}] by Q.short;
    sub f' [{follow('bfhijkl')}] by f.short;
    sub ff' [{follow('bfhijkl')}] by ff.short;
}} calt;
"""
features+=spacing(name)
for ttf in [False,True]:
    fb=FontBuilder(1900,isTTF=ttf)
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
        fb.setupCFF(ps,dict(FullName=family+' Regular',FamilyName=family,Weight=style,version=version),outlines,{})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1890,descent=-510,lineGap=0)
    fb.setupNameTable(dict(familyName=family,styleName=style,uniqueFontIdentifier=ps+'-'+version,
       fullName=family+' Regular',psName=ps,version='Version '+version,
       description='A display roman drawn for Otherworld from the original wordmark.',
       licenseDescription='Private development build for Otherworld. All rights reserved.'))
    fb.setupOS2(sTypoAscender=1890,sTypoDescender=-510,sTypoLineGap=0,
        usWinAscent=1950,usWinDescent=550,fsSelection=192,version=4,sCapHeight=1430,sxHeight=940,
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
