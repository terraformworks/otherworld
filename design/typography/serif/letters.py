"""Otherworld Serif. Drawing units follow the original logo's SVG coordinate system.
Cap line 3, x-height 52, baseline 146, bowl overshoot 3. Each piece is one
even-odd shape. Pieces are united before the final conversion to font units.
"""
from pathlib import Path
import sys
from xml.etree import ElementTree
from fontTools.svgLib.path import parse_path
import pathops
from math import hypot

shapes, advances, centers = {}, {}, {}
def piece(p):
    if isinstance(p,pathops.Path): return p
    q=pathops.Path()
    parse_path(p,q.getPen())
    q.fillType=pathops.FillType.EVEN_ODD
    q.simplify()
    return q

def union(*items):
    q=pathops.Path()
    for item in items: q.addPath(piece(item))
    q.simplify()
    return q

def move(p,x=0,y=0,sx=1,sy=1):
    return piece(p).transform(sx,0,0,sy,x,y)

def add(c,*items,left=4,right=4,center=None,width=None):
    p=union(*items)
    x,_,X,_=p.bounds
    shapes[c]=move(p,left-x)
    advances[c]=width or round(X-x+left+right,1)
    centers[c]=center+left-x if center is not None else advances[c]/2

def dot(x,y,r,ry=None):
    return move('M1 0C1 .5523 .5523 1 0 1C-.5523 1 -1 .5523 -1 0C-1 -.5523 -.5523 -1 0 -1C.5523 -1 1 -.5523 1 0Z',x,y,r,ry or r)

def bar(x,y,w,h):
    return f'M{x} {y}h{w}v{h}h{-w}Z'

def line(x,y,X,Y,t=6):
    k=t/2/hypot(X-x,Y-y)
    a,b=(Y-y)*k,(x-X)*k
    return f'M{x+a} {y+b}L{X+a} {Y+b}L{X-a} {Y-b}L{x-a} {y-b}Z'

mark=[]
for ch,node in zip('Otherworld',ElementTree.parse(Path(__file__).with_name('Otherworld.svg')).getroot()):
    p=piece(node.attrib['d'])
    mark.append(move(p,float(node.attrib['transform'].split('(')[1].split()[0])))
    add(ch,p, left=5 if ch in 'Oeo' else 3,right=5 if ch in 'Oeo' else 3)
add('Otherworld',*mark,left=2,width=947)

# Lowercase. The angled entry on h and the rounded y terminal recur throughout.
add('a','M7 74C11 57 28 51 48 51C70 51 80 60 80 81V128Q80 144 93 134L95 137Q88 149 76 149Q62 149 61 132Q48 149 29 149C11 149 3 138 3 125C3 108 17 101 61 87V76Q61 57 44 57Q28 57 27 71C27 92 6 89 7 74Z M61 93C30 104 23 109 23 122Q23 138 37 138Q50 138 61 125Z')
add('b','M1 15V12Q19 8 29 0L31 1V70Q46 51 65 51C87 51 101 68 101 94C101 127 80 149 48 149Q30 149 12 141V27Q12 16 1 15Z M31 78V119Q31 143 53 143C71 143 81 127 81 104C81 79 71 62 54 62Q41 62 31 78Z',right=5)
add('c','M84 74C84 89 65 88 64 75Q62 56 46 57C29 57 19 74 19 94C19 118 31 136 52 136Q72 136 84 116L87 118Q76 149 45 149C18 149 0 129 0 101C0 73 21 51 48 51Q78 51 84 74Z',left=5)
add('f','M0 146V143Q13 141 13 128V60H1V55L13 51V43C13 15 27 -1 49 -1C65 -1 73 6 73 14C73 26 56 28 53 16Q50 4 43 5Q32 5 32 32V52H57V60H32V125Q32 141 50 143V146Z',left=3,right=-14,center=23)
add('g','M10 82C10 63 26 51 49 51Q61 51 71 56L102 53V64L80 62Q88 70 88 82C88 101 71 114 48 114Q40 114 33 112Q17 125 37 127L69 128C91 129 99 137 99 151C99 174 70 192 37 192C15 192 2 184 2 172Q2 158 23 146Q-3 134 28 110Q10 102 10 82Z M28 78C28 96 36 109 50 109Q70 109 70 86C70 69 62 56 48 56Q28 56 28 78Z M28 148Q17 155 17 165C17 178 32 182 49 182C69 182 86 173 86 161Q86 150 66 150Z',left=3,right=1)
stem='M0 146V143Q12 141 12 128V79Q12 68 1 66V63Q19 58 29 51L31 52V128Q31 141 43 143V146Z'
add('ı',stem)
add('i',stem,dot(21,20,11))
j='M1 66V63Q20 58 29 51L31 52V144C31 173 21 192 -2 192C-13 192 -21 188 -21 180C-21 170 -9 167 -4 176Q0 186 5 186Q12 186 12 159V79Q12 68 1 66Z'
add('j',j,dot(21,20,11),left=-17,right=11,center=21)
add('ȷ',j,left=-17,right=11,center=21)
tall='M0 146V143Q12 141 12 128V23Q12 16 1 15V12Q19 8 29 0L31 1V128Q31 141 43 143V146Z'
add('k',tall,'M28 107L63 71Q77 57 60 55V52H102V55Q87 57 72 71L51 91L86 131Q95 142 104 143V146H56V143Q69 141 61 132L38 104L29 113Z',left=3,right=1)
shoulder='M29 72Q47 51 67 51C84 51 95 61 95 83V130Q95 141 107 143V146H65V143Q76 141 76 130V86Q76 62 58 62Q42 62 29 79Z'
add('n',stem,shoulder,left=3,right=3)
add('m',stem,shoulder,move(shoulder,64),left=3,right=3)
add('p','M0 189V186Q12 184 12 170V79Q12 68 1 66V63Q19 58 29 51L31 52V69Q46 51 65 51C87 51 101 68 101 94C101 127 80 149 48 149Q39 149 31 146V169Q31 183 48 186V189Z M31 78V119Q31 143 53 143C71 143 81 127 81 104C81 79 71 62 54 62Q41 62 31 78Z',left=2,right=5)
add('q','M71 131Q59 149 39 149C16 149 1 132 1 105C1 70 24 51 53 51Q70 51 81 57L88 51H90V171Q90 183 103 186V189H55V186Q71 184 71 169Z M71 81Q71 57 50 57C30 57 21 75 21 97C21 120 31 139 48 139Q62 139 71 124Z',left=5)
add('s','M68 55L70 82H66Q59 57 38 57Q19 57 19 71C19 93 75 88 75 121C75 139 60 149 37 149Q21 149 6 143L4 114H8Q16 143 39 143Q59 143 59 127C59 105 4 110 4 78C4 61 18 51 39 51Q53 51 68 55Z',left=6,right=6)
add('u','M0 56V53L29 51V114Q29 138 47 138Q62 138 74 123V74Q74 60 59 57V53L93 51V124Q93 134 104 136V139L76 149L74 148V130Q58 149 39 149Q10 149 10 117V71Q10 59 0 56Z')
v='M0 52H45V55Q31 57 36 70L59 124L78 72Q84 57 68 55V52H101V55Q91 58 85 73L55 149H49L15 72Q9 57 0 55Z'
add('v',v,left=1,right=1)
# Text cut, for sentences rather than headlines: w stands on two straight strokes, like W and y.
if 'Text' in sys.argv:
    add('w','M0 52H45V55Q32 57 37 70L59 124L78 78L75 71Q69 57 56 55V52H103V55Q89 57 94 70L116 124L135 72Q141 57 125 55V52H157V55Q148 57 142 72L112 149H106L81 90L57 149H51L16 72Q10 57 0 55Z',left=1,right=1)
add('x','M1 146V143Q12 141 24 126L45 99L22 66Q14 56 4 55V52H51V55Q38 57 45 67L57 85L71 67Q79 56 65 55V52H99V55Q89 57 77 70L61 91L87 129Q96 142 105 143V146H56V143Q70 140 63 130L49 105L30 130Q21 141 36 143V146Z',left=1,right=1)
add('y','M0 52H45V55Q31 57 36 70L59 124L78 72Q84 57 68 55V52H101V55Q91 58 85 73L49 163Q37 193 16 193C-4 193 -5 171 9 171C18 171 18 180 25 180Q35 180 48 146L15 72Q9 57 0 55Z',left=1,right=1)
add('z','M3 146V143L63 58H37Q15 58 10 82H6L9 52H87V55L27 140H55Q78 140 85 113H89L85 146Z')

# Roman capitals. Shared feet and flared, slightly concave terminal strokes.
cap='M0 146V143Q16 141 16 125V24Q16 8 0 6V3H54V6Q38 8 38 24V125Q38 141 54 143V146Z'
thin='M0 146V143Q17 141 17 122V24Q17 8 0 6V3H42V6Q24 8 24 24V122Q24 141 42 143V146Z'
add('I',cap,left=6,right=6)
add('A','M0 146V143Q13 140 22 118L70 1H76L126 124Q133 141 145 143V146H89V143Q108 141 101 123L90 96H39L30 120Q22 141 43 143V146Z M42 89H87L64 32Z',left=1,right=1)
add('B','M0 146V143Q16 141 16 125V24Q16 8 0 6V3H63C93 3 115 13 115 37Q115 63 82 71C109 74 124 87 124 107Q124 146 66 146Z M38 10V69H52C79 69 92 58 92 38Q92 7 54 9Z M38 75V123Q38 140 59 140C86 140 100 128 100 107Q100 75 58 75Z',right=6)
C='M129 11L132 52H128C120 21 103 6 77 6C45 6 25 31 25 70C25 112 47 142 81 142C106 142 122 126 131 99H135L129 135Q111 149 77 149C32 149 1 120 1 78C1 34 33 0 77 0Q106 0 129 11Z'
add('C',C,left=6,right=6)
add('D','M0 146V143Q16 141 16 125V24Q16 8 0 6V3H62C115 3 147 28 147 73C147 122 111 146 64 146Z M38 10V122Q38 140 63 140C101 140 123 117 123 76C123 32 100 9 58 9Z',right=6)
top='M2 3H110L113 36H109Q103 10 76 10H38V70H65Q84 70 86 48H90V99H86Q84 77 65 77H38V124Q38 141 58 143V146H0V143Q16 141 16 125V24Q16 8 0 6V3Z'
foot='M19 146V106H38V123Q38 139 55 139H76Q103 139 113 107H117L110 146Z'
add('E',top,foot)
add('F',top,right=1)
add('G','M129 11L132 49H128Q116 6 76 6C45 6 25 31 25 70C25 112 47 143 81 143Q102 143 113 132V104Q113 87 92 85V82H150V85Q135 87 135 104V135Q112 149 77 149C32 149 1 120 1 78C1 34 33 0 77 0Q106 0 129 11Z',left=6)
add('H',cap,move(cap,98),bar(30,69,89,7))
add('J','M31 3H86V6Q70 8 70 24V102Q70 149 30 149C12 149 0 141 0 129C0 115 19 113 22 128Q24 143 34 143Q48 143 48 112V24Q48 8 31 6Z',left=2)
add('K',cap,'M33 84L95 23Q110 8 88 6V3H137V6Q123 8 106 23L58 70L118 130Q130 142 143 143V146H79V143Q101 140 89 128L43 84L33 93Z',right=0)
add('L','M0 146V143Q16 141 16 125V24Q16 8 0 6V3H58V6Q38 8 38 24V130H22V146Z',foot,right=1)
add('M','M0 146V143Q17 141 17 120L20 26Q20 8 2 6V3H42L93 112L141 3H180V6Q164 7 164 25L167 124Q168 141 184 143V146H127V143Q145 141 145 124L142 19L87 147H82L27 26L24 119Q23 141 44 143V146Z',center=92)
add('N','M0 146V143Q17 141 17 120V23Q10 9 0 6V3H36L126 112V29Q126 8 105 6V3H151V6Q133 8 133 29V149H128L24 31V120Q24 141 45 143V146Z')
P='M0 146V143Q16 141 16 125V24Q16 8 0 6V3H61C97 3 119 15 119 43C119 70 96 87 61 87H38V124Q38 141 58 143V146Z M38 10V79Q44 81 57 81C83 81 95 67 95 45Q95 9 55 9Z'
add('P',P)
# Carry the inner slant of O through a single continuous tail.
add('Q','M74 3C116 3 146 31 146 74C146 106 131 130 103 142C122 147 137 177 162 164L164 167C147 183 125 181 106 167C90 155 82 149 69 148C29 147 2 115 2 77C2 35 32 3 74 3Z M67 10C42 10 24 32 24 70C24 108 44 141 79 141C110 141 123 111 123 80C123 42 104 10 67 10Z',left=5,right=-13)
add('R','M0 146V143Q16 141 16 125V24Q16 8 0 6V3H61C97 3 118 16 118 42C118 64 102 77 77 82C92 86 100 103 111 122C119 135 127 142 137 143V146C109 149 100 144 88 123L73 97Q66 85 54 85H38V124Q38 141 57 143V146Z M38 10V78Q44 79 56 79C83 79 94 65 94 44Q94 9 55 9Z',right=3)
S='M95 8L97 43H93C87 20 73 6 53 6C35 6 23 15 23 30C23 47 37 55 63 66C87 76 104 85 104 109C104 133 83 149 53 149Q24 149 5 138L2 100H6C14 129 31 143 54 143C73 143 86 132 86 117C86 100 73 93 47 82C21 71 6 61 6 39C6 16 26 0 54 0Q76 0 95 8Z'
add('S',S,left=6,right=6)
add('T','M3 3H132L134 41H130Q125 10 100 10H78V124Q78 141 97 143V146H37V143Q56 141 56 124V10H34Q9 10 4 41H0Z',left=2,right=2)
add('U','M0 3H55V6Q38 8 38 24V89C38 126 53 139 81 139C107 139 122 122 122 89V29Q122 8 101 6V3H147V6Q129 8 129 29V89C129 130 109 149 74 149C36 149 16 131 16 91V24Q16 8 0 6Z')
add('V','M0 3H57V6Q38 8 45 26L84 119L119 28Q127 8 106 6V3H149V6Q137 9 128 30L79 149H73L21 25Q13 8 0 6Z',left=1,right=1)
add('W','M0 3H55V6Q37 7 43 26L75 117L104 39L98 24Q92 8 78 6V3H135V6Q116 8 123 26L156 117L186 28Q193 8 171 6V3H215V6Q202 9 194 31L152 149H146L108 49L71 149H65L20 26Q13 8 0 6Z',left=1,right=1)
add('X','M1 146V143Q16 141 31 121L65 75L28 23Q17 8 3 6V3H62V6Q43 9 53 23L80 61L107 23Q117 8 96 6V3H142V6Q128 8 113 27L84 67L126 126Q138 142 151 143V146H91V143Q111 140 100 125L69 81L38 124Q26 141 47 143V146Z',left=1,right=1)
add('Y','M0 3H59V6Q40 9 49 25L81 80L111 26Q121 8 100 6V3H143V6Q131 8 119 28L85 88V124Q85 141 104 143V146H44V143Q63 141 63 124V90L23 23Q14 8 0 6Z',left=1,right=1)
add('Z','M8 3H126V6L29 139H80Q112 139 122 105H126L121 146H0V143L97 10H46Q15 10 9 40H5Z')

# Proportional lining figures
add('0','M54 0C88 0 107 30 107 74C107 117 87 149 53 149C19 149 0 119 0 76C0 33 20 0 54 0Z M51 6C29 6 23 38 23 69C23 112 34 143 56 143C78 143 84 113 84 81C84 38 73 6 51 6Z',left=6,right=6)
add('1','M3 146V143Q27 141 27 124V34Q27 23 1 25V21Q27 14 44 0H48V124Q48 142 70 143V146Z',left=6,right=6)
add('2','M1 146V141C20 117 77 74 77 36C77 18 66 9 51 9Q25 9 25 36C25 53 3 54 3 38C3 18 26 0 55 0C81 0 99 14 99 38C99 70 61 96 21 128H73Q94 128 100 106H104L97 146Z',left=6,right=6)
add('3','M5 30Q17 0 53 0C78 0 94 13 94 32Q94 57 61 68Q102 73 102 104C102 131 77 149 45 149C20 149 1 138 1 123C1 110 19 107 23 122Q27 143 47 143C66 143 79 129 79 109Q79 73 34 73V68Q72 64 72 35C72 18 62 10 47 10Q24 10 9 32Z',left=6,right=6)
add('4','M1 106V99L77 0H84V93H107V106H84V126Q84 142 101 143V146H43V143Q64 142 64 126V106Z M14 93H64V28Z',left=5,right=5)
add('5','M20 3H96L91 21H24L18 61C60 43 104 59 104 98C104 127 81 149 48 149C20 149 2 135 2 123C2 108 21 106 25 123Q28 143 49 143C69 143 82 127 82 105C82 73 51 62 13 71L10 69Z',left=5,right=6)
six='M93 3C53 9 26 37 23 78Q39 58 64 58C89 58 107 75 107 102C107 128 85 149 55 149C22 149 1 124 1 86C1 40 37 4 92 -2Z M23 86C23 120 37 143 56 143C74 143 85 128 85 105C85 81 72 68 55 68Q37 68 23 86Z'
add('6',six,left=6,right=6)
add('7','M6 3H108V8C79 55 60 103 54 146H31Q48 90 94 21H34Q12 21 5 45H1Z',left=5,right=5)
add('8','M31 76Q6 61 6 40C6 17 26 0 55 0C81 0 100 14 100 34Q100 54 73 69Q105 84 105 109C105 133 82 149 52 149C23 149 1 135 1 112Q1 89 31 76Z M66 66Q82 53 82 35Q82 6 53 6Q26 6 26 29Q26 49 66 66Z M37 79Q20 92 20 112Q20 143 54 143Q85 143 85 118Q85 98 37 79Z',left=6,right=6)
add('9',move(six,108,147,-1,-1),left=6,right=6)

# Punctuation and typographic marks
add('.',dot(0,136,12),left=10,right=10)
comma='M4 176Q21 165 20 146C-9 153 -6 121 10 121Q27 121 27 143Q27 166 6 180Z'
add(',',comma,left=9,right=9)
add(':',dot(0,136,11),dot(0,66,11),left=12,right=12)
add(';',comma,dot(11,66,11),left=10,right=10)
drop='M5 0Q-2 0 -2 12L3 92H8L13 12Q13 0 5 0Z'
add("'",move(drop,0,3,1,.62),left=10,right=10)
add('"',move(drop,0,3,1,.62),move(drop,26,3,1,.62),left=10,right=10)
add('!',move(drop,0,1,1.44,1.14),dot(6,136,12),left=16,right=16)
add('?','M31 105C26 75 64 59 64 30Q64 6 42 6Q23 6 23 25C23 46 1 46 1 29Q1 0 45 0Q86 0 86 31C86 64 36 71 36 105Z',dot(34,136,12),left=7,right=7)
for a,b in [('!','¡'),('?','¿')]:add(b,move(shapes[a],0,198,-1,-1),left=9,right=9)
quote=move(comma,0,-118)
for a,b,p in [('’','”',quote),('‘','“',move(quote,27,66,-1,-1)),('‚','„',comma)]:
    add(a,p,left=7,right=7)
    add(b,p,move(p,33),left=7,right=7)
add('…',*[dot(i*47,136,11) for i in range(3)],left=12,right=12)
add('•',dot(0,88,21),left=12,right=12)
add('·',dot(0,93,11),left=10,right=10)
for a,w in [('-',52),('–',95),('—',190),('‑',52),('‐',52),('‒',94)]:add(a,bar(0,90,w,10 if w<70 else 7),left=8,right=8)
add('_',bar(0,170,97,7),left=0,right=0)
for a,b,p in [('(',')','M56 -8C29 17 19 48 19 88Q19 149 56 184L53 188C17 162 0 130 0 90C0 48 18 13 53 -12Z'),
              ('[',']','M1 -7H52V0H18V178H52V185H1Z'),
              ('{','}','M65 -8V-3Q35 -2 39 32L43 55Q46 82 15 88Q46 94 43 121L39 144Q35 178 65 179V184Q16 185 22 143L26 116Q30 92 2 91V85Q30 84 26 60L22 33Q16 -9 65 -8Z'),
              ('‹','›','M0 97L40 55L44 58L18 99L44 139L40 142L0 101Z')]:
    add(a,p,left=9,right=9);add(b,move(p,0,0,-1),left=9,right=9)
for a,b in [('«','‹'),('»','›')]:add(a,shapes[b],move(shapes[b],40),left=7,right=7)
add('/',line(0,168,66,-9,8),left=3,right=3)
add(chr(92),line(0,-9,66,168,8),left=3,right=3)
add('|',bar(0,-10,8,187),left=18,right=18)
add('¦',bar(0,-10,8,82),bar(0,94,8,82),left=18,right=18)
from math import cos,sin,pi
def rotate(p,a):
    return piece(p).transform(cos(a),sin(a),-sin(a),cos(a),0,0)
add('*',*[move(rotate('M-2 0L-6 -27Q-6 -34 0 -34Q6 -34 6 -27L2 0Z',i*pi/3),0,37) for i in range(6)],left=7,right=7)
add('#',line(39,3,13,146,8),line(84,3,58,146,8),bar(6,49,97,11),bar(0,93,97,11),left=7,right=7)
add('&','M154 64V68Q138 69 129 86L110 116Q127 138 142 138Q152 138 157 129L161 131Q154 149 133 149Q111 149 97 131Q75 149 48 149C19 149 3 133 3 112Q3 86 41 67Q25 45 25 32Q25 0 63 0Q94 0 94 25Q94 44 61 60L105 110Q129 69 101 68V64Z M57 55Q79 42 79 24Q79 6 63 6Q45 6 45 25Q45 40 57 55Z M45 72Q24 84 24 103C24 136 60 151 92 125Z',left=5,right=3)
add('@','M129 48L117 102Q112 124 125 124C142 124 154 101 154 73C154 39 129 14 91 14C45 14 15 50 15 94C15 134 45 161 86 161Q114 161 134 145L139 151Q119 170 84 170C37 170 3 139 3 94C3 45 42 6 91 6C134 6 165 34 165 73C165 112 142 132 120 132Q101 132 100 114Q84 133 67 133Q41 133 41 101C41 71 66 43 92 43Q109 43 113 56L116 48Z M108 73Q110 50 94 50C76 50 59 77 59 103Q59 122 73 122C90 122 104 99 108 73Z',left=8,right=8)
def ring(x,y,r,t=7):
    return piece(f'M{x-r} {y}a{r} {r} 0 1 0 {r*2} 0a{r} {r} 0 1 0 {-r*2} 0Z M{x-r+t} {y}a{r-t} {r-t} 0 1 0 {2*(r-t)} 0a{r-t} {r-t} 0 1 0 {-2*(r-t)} 0Z')
add('%',ring(31,36,32,11),ring(111,114,32,11),line(21,147,122,3,7),left=7,right=7)
add('‰',shapes['%'],ring(193,114,32,11),left=7,right=7)
add('°',ring(35,30,29,8),left=8,right=8)
for a,b in [('©','C'),('®','R')]:
    add(a,ring(0,75,74),move(shapes[b],-38,37,.5,.5),left=8,right=8)
add('™',move(shapes['T'],0,3,.4,.4),move(shapes['M'],57,3,.4,.4),left=6,right=6)
add('℠',move(shapes['S'],0,3,.4,.4),move(shapes['M'],49,3,.4,.4))
add('№',move(shapes['N'],0,0,.88,1),move(shapes['o'],134,-22,.59,.59),bar(136,78,58,7))
add('$',S,bar(50,-12,7,172),left=7,right=7)
add('¢',shapes['c'],line(60,29,36,168),left=8,right=8)
add('€',C,bar(-8,60,100,7),bar(-8,83,93,7),left=5,right=6)
add('£','M1 146V140Q29 132 29 99V83H3V76H28Q22 53 22 42Q22 0 69 0C94 0 109 14 109 29C109 42 90 44 88 30Q85 6 67 6Q43 6 43 35Q43 51 48 76H89V83H49Q51 113 24 133Q43 125 62 130Q107 142 113 111H117Q116 154 77 148Q29 134 1 146Z')
add('¥',shapes['Y'],bar(23,87,100,7),bar(23,106,100,7))
add('₹','M7 3H110L106 10H65Q83 18 87 38H109L105 45H87C85 68 65 82 36 84Q39 86 43 90L82 128Q94 141 108 143V146H93Q77 146 65 135L7 83V78Q64 79 67 45H5L9 38H67C65 17 51 10 26 10H17Q8 10 4 20H0Z',left=6,right=5)
add('¤',ring(0,81,46,10),*[line(35*i,81+32*k,53*i,81+50*k,9) for i in (-1,1) for k in (-1,1)])
add('¶','M100 3V8Q87 10 87 24V174H79V11H62V174H54V91Q1 90 1 45Q1 3 52 3Z')
add('§','M23 42Q12 33 12 24Q12 -2 46 -2Q77 -2 77 18C77 31 61 29 60 18Q59 4 44 4Q28 4 28 16C28 33 87 52 87 78Q87 99 65 110Q76 119 76 130Q76 155 42 155Q10 155 10 135C10 122 27 126 28 136Q29 149 44 149Q60 149 60 137C60 119 1 100 1 74Q1 54 23 42Z M28 46Q-1 69 60 106Q89 83 28 46Z',left=8,right=8)
add('†',bar(27,4,9,156),bar(0,44,63,10))
add('‡',shapes['†'],bar(4,111,63,10))
for c,ps in {
    '+':[bar(0,74,102,9),bar(46,28,10,101)],'−':[bar(0,74,102,9)],
    '=':[bar(0,58,102,9),bar(0,90,102,9)],'±':[bar(0,58,102,9),bar(46,12,10,101),bar(0,129,102,9)],
    '×':[line(10,38,91,119,10),line(91,38,10,119,10)],
    '÷':[bar(0,74,102,9),dot(51,43,8),dot(51,114,8)],
    '<':['M0 74L99 29V39L11 78L99 117V127L0 82Z'],
    '>':['M99 74L0 29V39L88 78L0 117V127L99 82Z'],
    '¬':[bar(0,61,102,9),bar(93,65,9,46)]}.items(): add(c,*ps,left=14,right=14)
add('≠',shapes['='],line(34,137,93,21,8),left=14,right=14)
for c,b in [('≤','<'),('≥','>')]:add(c,move(shapes[b],0,-8),bar(14,129,99,8),left=14,right=14)
wave='M0 85Q15 51 51 72Q80 88 95 67L99 69Q84 104 48 83Q21 67 4 88Z'
add('~',wave,left=9,right=9)
add('≈',move(wave,0,-15),move(wave,0,15),left=12,right=12)
add('^',line(0,73,42,3,9),line(38,3,80,73,9),left=10,right=10)
for i,c in enumerate('→↗↑↖←↙↓↘'):
    add(c,move(rotate('M-72 -4H55L14 -45L20 -51L72 0L20 51L14 45L55 4H-72Z',-pi*i/4),0,76),left=9,right=9)
add('↔',move('M-55 -4H55L14 -45L20 -51L72 0L20 51L14 45L55 4H-55L-14 45L-20 51L-72 0L-20 -51L-14 -45Z',0,76),left=9,right=9)

# Latin extensions and accents
import unicodedata as ud
add('Æ','M0 146V143Q14 140 25 121L86 19Q91 8 75 6V3H124V6Q103 8 103 19V122Q103 140 120 143V146H64V143Q81 141 81 122V100H47L34 121Q23 141 46 143V146Z M51 93H81V42Z',move(top,65),move(foot,65))
add('æ','M7 74C11 57 28 51 48 51Q69 51 77 69Q91 51 114 51Q153 51 154 91H86C86 119 99 136 121 136Q139 136 152 117L155 119Q144 149 113 149Q83 149 70 123Q53 149 30 149C12 149 3 138 3 125C3 108 17 101 64 87V76Q64 57 44 57Q28 57 27 71C27 92 6 89 7 74Z M64 93Q22 106 23 122Q23 138 37 138Q53 138 67 117Q64 107 64 93Z M87 85L133 84Q132 57 112 57Q92 57 87 85Z')
add('Œ',move(shapes['D'],147,149,-1,-1),move(top,92),move(foot,92))
add('œ',shapes['o'],move(shapes['e'],80),left=5,right=5)
add('Ø',shapes['O'],line(21,156,136,-8,7),left=6,right=6)
add('ø',shapes['o'],line(11,156,94,44,6),left=5,right=5)
add('ß','M0 146V143Q12 141 12 130V56Q12 0 58 0Q95 0 95 26C95 48 61 52 61 66C61 82 106 84 106 116C106 135 91 149 70 149C56 149 44 143 44 134C44 123 57 122 61 134Q63 143 73 143Q88 143 88 126C88 103 49 99 49 74C49 57 74 46 74 25Q74 6 56 6Q31 6 31 48V130Q31 141 42 143V146Z')
add('ẞ','M0 146V143Q16 141 16 125V56Q16 0 72 0C96 0 109 8 119 20L81 66Q132 82 132 113C132 142 101 158 55 144V112H59Q65 143 88 143Q110 143 110 121C110 98 87 89 63 80L62 76L98 25Q90 6 71 6Q38 6 38 53V125Q38 141 54 143V146Z')
add('Ł',shapes['L'],line(-3,94,80,47,7))
add('ł',shapes['l'],line(-4,98,59,56,7))
add('Đ',shapes['D'],bar(-4,70,80,7))
add('Ð',shapes['Đ'])
add('đ',shapes['d'],bar(49,24,56,6))
add('Ŧ',shapes['T'],bar(31,63,77,7))
add('ŧ',shapes['t'],bar(5,79,58,6))
add('Ħ',shapes['H'],bar(2,32,156,7))
add('ħ',shapes['h'],bar(-2,29,60,6))
add('Þ',cap,'M27 34H61C97 34 119 46 119 74C119 101 96 118 61 118H27Z M38 41V110Q44 112 57 112C83 112 95 98 95 76Q95 40 55 40Z')
add('þ',shapes['p'],'M3 15V12Q21 8 31 0L33 1V120H14V23Q14 16 3 15Z')
add('ð','M17 4L20 0Q97 27 97 95C97 127 78 149 48 149C19 149 1 129 1 102C1 69 24 52 48 52Q61 52 72 61Q63 31 17 4Z M47 59C29 59 21 76 21 96C21 124 34 143 54 143Q77 143 77 104C77 79 66 59 47 59Z',line(20,41,76,5,6))
add('ƒ',shapes['f'],'M16 124Q16 181 3 181Q-1 181 -5 174C-11 164 -24 172 -20 180Q-16 189 -1 189Q35 189 35 124Z',left=-16,right=-6)
add('ſ','M0 146V143Q13 141 13 128V43C13 15 27 -1 49 -1C65 -1 73 6 73 14C73 26 56 28 53 16Q50 4 43 5Q32 5 32 32V125Q32 141 50 143V146Z',left=3,right=-12)
add('Ŋ','M0 146V143Q17 141 17 120V23Q10 9 0 6V3H36L126 112V29Q126 8 105 6V3H151V6Q133 8 133 29V147C133 178 117 192 96 192C72 192 75 169 89 169Q95 169 100 178Q117 195 119 140L24 31V120Q24 141 45 143V146Z')
add('ŋ',stem,'M29 72Q47 51 67 51C84 51 95 61 95 83V144C95 173 85 192 62 192C51 192 43 188 43 180C43 170 55 167 60 176Q64 186 69 186Q76 186 76 159V86Q76 62 58 62Q42 62 29 79Z')
add('ĸ',stem,'M28 107L63 71Q77 57 60 55V52H102V55Q87 57 72 71L51 91L86 131Q95 142 104 143V146H56V143Q69 141 61 132L38 104L29 113Z')
add(chr(173),shapes['-'],left=8,right=8)
add('Ĳ',shapes['I'],move(shapes['J'],63))
add('ĳ',shapes['i'],move(shapes['j'],51))
add('Ŀ',shapes['L'],dot(80,72,10))
add('ŀ',shapes['l'],dot(57,70,10))
add('ŉ',shapes['n'],move(quote,-6,-3))
add('µ',shapes['u'],bar(14,106,19,83))
add('ª',move(shapes['a'],0,-27,.6,.6))
add('º',move(shapes['o'],0,-27,.6,.6))
for c,i in zip('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789'):add(c,move(shapes[i],0,1,.56,.56))
for c,a,b in [('¼','1','4'),('½','1','2'),('¾','3','4')]:
    add(c,move(shapes[a],0,1,.55,.55),line(23,146,117,3,6),move(shapes[b],87,65,.55,.55))
acute='M-12 37L5 6Q10 -1 17 4Q22 9 15 15L-8 39Z'
hat='M-29 36L-5 5H5L29 36L26 39L0 19L-26 39Z'
acc={'́':acute,'̀':move(acute,0,0,-1),'̂':hat,'̌':move(hat,0,43,1,-1),
     '̈':union(dot(-19,22,10),dot(19,22,10)),'̇':dot(0,22,10),
     '̃':move(wave,-33,-30,.67,.67),'̄':bar(-29,22,58,8),
     '̆':'M-29 9H-24Q0 41 24 9H29Q25 38 0 38Q-25 38 -29 9Z',
     '̊':ring(0,19,18,6),'̋':union(move(acute,-17,0,.88),move(acute,10,0,.88)),
     '̧':'M0 143H7L0 156C27 156 24 190 -18 182L-17 177C10 180 11 162 -8 162L-10 160Z',
     '̨':'M0 144H8C-17 161 -10 184 10 172L12 175C-7 197 -41 174 0 144Z',
     '̦':move(comma,-11,45,.68,.68)}
for a,c in zip('´`ˆˇ¨˙˜¯˘˚˝¸˛',acc):add(a,acc[c],left=10,right=10)
add('ʼ',quote,left=7,right=7)
add('′',move(drop,0,0,1,.64).transform(1,0,-.32,1,0,0))
add('″',shapes['′'],move(shapes['′'],24))
add('∆','M0 146L62 1H69L132 146Z M16 136H110L62 22Z')
bases={}
for code in [*range(192,384),0x218,0x219,0x21a,0x21b,0x1e80,0x1e81,0x1e82,0x1e83,0x1e84,0x1e85,0x1ef2,0x1ef3]:
    c=chr(code)
    if c in shapes:continue
    a,b=ud.normalize("NFD",c)
    base=shapes[{'i':'ı','j':'ȷ'}.get(a,a)]
    x=centers[a]
    if b in '̧̨̦':
        if b=='̨': x+=advances[a]*.29
        if a=='g':accent=move(quote,x+10,42,-.62,-.62)
        else:accent=move(acc[b],x,0)
    elif b=='̌' and a in 'dlt':
        accent=move(quote,advances[a]-6,-2,.63,.75)
    else:
        accent=move(acc[b],x,-47 if a.isupper() or a in 'hkl' else 0)
    shapes[c]=union(base,accent)
    advances[c]=advances[a]+(12 if b=='̌' and a in 'dlt' else 0)
    bases[c]=a
for c in '‐‑':bases[c]='-'
add('fi','M0 146V143Q13 141 13 128V60H1V55L13 51V45Q13 -1 57 -1Q89 -1 89 18C89 32 70 32 69 19Q68 5 52 5Q32 5 32 35V52H70L87 50V128Q87 141 100 143V146H55V143Q68 141 68 128V74Q68 60 55 60H32V125Q32 141 46 143V146Z')
add('fl','M0 146V143Q13 141 13 128V60H1V55L13 51V45C13 14 30 0 56 0Q72 0 87 4V128Q87 141 100 143V146H55V143Q68 141 68 128V27Q68 6 52 6Q32 6 32 35V52H57V60H32V125Q32 141 46 143V146Z')
add('.notdef','M0 3H98V146H0Z M7 10V139H91V10Z',left=8,right=8)

# The first arch ends inside the second stem. All three combinations
# share one shoulder, with no loose wedge between the two outer curves.
# A stepped arch: the first shoulder comes to rest inside the second
# stem below the crown. Match its crossbar exactly to the second f.
lead='M0 146V143Q13 141 13 128V60H1V55L13 51V45C13 18 27 1 50 1Q70 1 79 18L75 37C68 19 59 8 48 8Q32 8 32 40V52H73V60H32V125Q32 141 46 143V146Z'
for pair in ['f','fi','fl']:
    add('f'+pair,lead,move(shapes[pair],55-shapes[pair].bounds[0]),right=-14 if pair=='f' else 4)
for c,lig in zip('ﬀﬁﬂﬃﬄ',['ff','fi','fl','ffi','ffl']):
    shapes[c]=shapes[lig]
    advances[c]=advances[lig]

# Tuck the beak of f before ascenders. Kept separate so regular f retains
# the generous overhang, even when ligatures are turned off.
short_f='M0 146V143Q13 141 13 128V60H1V55L13 51V44Q13 0 45 0C62 0 67 22 54 22Q47 22 46 14Q45 6 41 6Q32 6 32 33V52H55V60H32V125Q32 141 47 143V146Z'
add('f.short',short_f,left=3,right=0)
add('ff.short',lead,move(short_f,55),right=0)
# The shortened tail allows the following descender to run free.
add('Q.short','M74 3C116 3 146 31 146 74C146 106 131 130 103 142C118 146 127 162 143 161L144 164C128 174 114 169 101 160C89 152 82 149 69 148C29 147 2 115 2 77C2 35 32 3 74 3Z M67 10C42 10 24 32 24 70C24 108 44 141 79 141C110 141 123 111 123 80C123 42 104 10 67 10Z',left=5,right=5)

# Discretionary pairs: one cross-stroke ties the two rising profiles together.
# Leave the default text rhythm alone, including the wordmark's original t.
add('tt',shapes['t'],move(shapes['t'],59),bar(57,52,22,8),left=3,right=3)
add('ft',shapes['f'],move(shapes['t'],55),bar(49,52,36,8),left=3,right=3)
