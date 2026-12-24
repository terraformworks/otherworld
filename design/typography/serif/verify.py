"""Verify every character, outlines, kerning and substitutions in all formats."""
from io import BytesIO
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
import uharfbuzz as hb
import os, sys
os.chdir(Path(__file__).parent)
reference=None
for ext in ('otf','ttf','woff2'):
    file=Path('fonts/OtherworldSerif'+('Text' if 'Text' in sys.argv else '')+'-Regular.'+ext)
    font=TTFont(file,checkChecksums=2)
    cmap=font.getBestCmap()
    assert len(cmap)==395 and len(font.getGlyphOrder())==407
    assert all(i in cmap for i in [*range(32,127),*range(160,384)])
    if reference is None:reference=cmap
    assert cmap==reference
    glyphs=font.getGlyphSet()
    for n in font.getGlyphOrder():
        pen=BoundsPen(glyphs)
        glyphs[n].draw(pen)
        if pen.bounds is None:
            assert n==cmap[32] or n==cmap[160]
        else:
            x,y,X,Y=pen.bounds
            assert y<Y and x<X and y>=-550 and Y<=1950,(n,pen.bounds)
    data=BytesIO()
    font.flavor=None
    font.save(data)
    face=hb.Font(hb.Face(data.getvalue()))
    def shape(s,**options):
        buf=hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(face,buf,options)
        return [font.getGlyphName(i.codepoint) for i in buf.glyph_infos],sum(k.x_advance for k in buf.glyph_positions)
    assert shape('Otherworld',ss01=True)==(['Otherworld'],9470)
    assert len(shape('Otherworld')[0])==10
    assert shape('Ta')[1]<shape('Ta',kern=False)[1]
    for lig in ('ff','fi','fl','ffi','ffl'):
        assert shape(lig)[0]==[lig] and len(shape(lig,liga=False)[0])==len(lig)
    for lig in ('ft','tt'):
        assert shape(lig,dlig=True)[0]==[lig]
        assert len(shape(lig)[0])==2
    for text,expected in (('Qy','Q.short'),('Qj','Q.short'),('ffh','ff.short'),('ffb','ff.short'),('fî','f.short')):
        assert shape(text)[0][0]==expected,(text,shape(text))
        assert shape(text,calt=False)[0][0]!=expected
    assert shape('Lu')[1]<shape('Lu',kern=False)[1]
    assert shape('RA')[1]>shape('RA',kern=False)[1]
    assert shape('AV')[1]<shape('AV',kern=False)[1]
    assert shape('₹')[0]==['uni20B9']
    assert '.notdef' not in shape('Lucy • Tacit • Manners • Meadow • Horizon • ₹1,250 • São Paulo • Zürich • Łódź')[0]
    print(ext, '395 mappings, 407 glyphs, Latin coverage, bounds, ss01, liga, dlig, calt and kern passed')
