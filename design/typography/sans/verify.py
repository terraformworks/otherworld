from io import BytesIO
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from pathlib import Path
import uharfbuzz as hb
from itertools import product

for (style,weight),ext in product([('Regular',400),('Medium',500),('Semibold',600)],('otf','ttf','woff2')):
    path=Path('fonts')/f'OtherworldSans-{style}.{ext}'
    f=TTFont(path,checkChecksums=2)
    assert f['OS/2'].usWeightClass==weight
    assert f['name'].getBestFamilyName()=='Otherworld Sans'
    assert f['name'].getBestSubFamilyName()==style
    cmap=f.getBestCmap()
    assert len(cmap)==388 and len(f.getGlyphOrder())==401
    assert all(k in cmap for k in [*range(32,127),*range(160,384)])
    gs=f.getGlyphSet()
    for name in f.getGlyphOrder():
        pen=BoundsPen(gs)
        gs[name].draw(pen)
        if name in [cmap[32],cmap[160]]:
            assert pen.bounds is None
            continue
        assert pen.bounds is not None,name
        x,y,X,Y=pen.bounds
        assert x<X and y<Y and y>=-580 and Y<=2000,(name,pen.bounds)
    data=BytesIO()
    f.flavor=None
    f.save(data)
    face=hb.Font(hb.Face(data.getvalue()))
    def shape(text,**features):
        buf=hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(face,buf,features)
        assert all(info.codepoint for info in buf.glyph_infos)
        return [(f.getGlyphName(info.codepoint),pos.x_advance) for info,pos in zip(buf.glyph_infos,buf.glyph_positions)]
    shape('Lucy • Tacit • ₹25,000.00 • Łódź • Zürich • Café • Otherworld')
    assert shape('a',ss01=True)[0][0]=='a.single'
    assert shape('0',zero=True)[0][0]=='zero.slash'
    assert len(set(w for n,w in shape('012345678911',tnum=True,zero=True)))==1
    assert shape('Ta')[0][1]<shape('Ta',kern=False)[0][1]
    print(path,'Latin coverage, bounds, weights and shaping passed')
