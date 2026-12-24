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

# Otherworld Sans. Baseline 146, caps 4, x-height 44. Scale tenfold at export.
def glyph(c,*ps,l=10,r=10):
    add(c,*ps,left=l,right=r)

def oval(x,y,rx,ry,dx=17,dy=15.5):
    return pathops.op(dot(x,y,rx,ry),dot(x,y,rx-dx,ry-dy),pathops.PathOp.DIFFERENCE)
def rect(w,h=142,x=0,y=4):
    return bar(x,y,w,h)

# Lowercase. Brisk ascenders, open apertures, a quiet angle in the rounded letters.
o='M51 42C81 42 103 64 103 95C103 125 81 148 51 148C21 148 0 125 0 95C0 65 21 42 51 42Z M50 57C30 57 17 73 17 94C17 116 31 133 52 133C72 133 86 117 86 96C86 74 71 57 50 57Z'
glyph('o',o,l=7.5,r=7.5)
bowl='M54 42C82 42 103 64 103 95C103 126 82 148 54 148Q29 148 16 129L16 146H0V44H16V62Q29 42 54 42Z M51 57C31 57 16 73 16 95C16 117 31 133 51 133C71 133 86 117 86 95C86 73 71 57 51 57Z'
glyph('b',bowl,bar(0,0,17,88),l=12,r=8)
glyph('d',move(shapes['b'],0,0,-1),l=8,r=12)
glyph('p',bowl,bar(0,105,17,83),l=12,r=8)
glyph('q',move(shapes['p'],0,0,-1),l=8,r=12)
glyph('a.single',move(bowl,0,0,-1),l=8,r=12)
glyph('a','M5 69C12 51 28 42 49 42C74 42 89 55 89 79V146H73V131C66 142 53 148 37 148C15 148 1 136 1 118C1 99 15 88 41 85L72 81V78Q72 56 48 56Q28 56 20 75Z M72 94L44 98C27 100 18 105 18 117Q18 134 40 134C59 134 72 121 72 103Z',l=8,r=11)
glyph('c','M94 69L80 77Q71 57 51 57C31 57 17 73 17 95C17 117 31 133 51 133Q72 133 81 113L95 120C87 138 72 148 51 148C21 148 0 126 0 95C0 64 21 42 51 42C71 42 87 52 94 69Z',l=8,r=6)
glyph('e','M98 100H17C19 122 33 134 53 134Q74 134 84 117L96 125Q83 148 52 148C21 148 0 127 0 95C0 64 22 42 51 42C82 42 101 66 98 100Z M17 87H81Q79 56 50 56C32 56 20 68 17 87Z',l=7.5,r=7.5)
glyph('f','M17 146V59H0V44H17V36C17 11 31 -2 56 -2Q63 -2 69 0L66 15Q61 13 56 13Q34 13 34 36V44H62V59H34V146Z',l=4,r=2)
glyph('g','M85 44H101V139C101 171 80 190 49 190C27 190 10 181 2 165L16 157Q27 175 50 175Q84 175 84 140V126Q71 144 48 144C21 144 0 122 0 93C0 64 21 42 48 42Q72 42 85 61Z M51 57C31 57 17 72 17 93C17 114 31 129 51 129C70 129 85 114 85 93C85 72 70 57 51 57Z',l=8,r=12)
n='M0 146V44H16V61Q27 42 51 42C77 42 92 58 92 87V146H75V89Q75 57 49 57C30 57 17 71 17 92V146Z'
glyph('n',n,l=12.5,r=11.5)
glyph('h',n,bar(0,0,17,79),l=12.5,r=11.5)
glyph('u',move(n,92,190,-1,-1),l=11.5,r=12.5)
glyph('m','M0 146V44H16V61Q26 42 48 42Q71 42 80 64Q93 42 117 42C141 42 155 58 155 85V146H138V87Q138 57 114 57C96 57 86 72 86 91V146H69V87Q69 57 45 57C28 57 17 71 17 91V146Z',l=12.5,r=11.5)
for ch in ['i','ı']:glyph(ch,bar(0,44,17,102),*([dot(8.5,13,11.5)] if ch=='i' else []),l=12,r=12)
for ch in ['j','ȷ']:
    add(ch,'M0 44H17V155Q17 190 -15 190Q-23 190 -28 188L-26 174Q0 178 0 155Z',*([dot(8.5,13,11.5)] if ch=='j' else []),left=-14,right=14,center=8.5)
glyph('k','M0 146V0H17V92L64 44H85L44 86L90 146H69L32 98L17 113V146Z',l=12,r=3)
glyph('l','M0 0H17V119Q17 136 32 132L34 146Q30 148 24 148Q0 148 0 121Z',l=12,r=4)
glyph('r','M0 146V44H16V65Q26 40 57 43V60Q17 56 17 99V146Z',l=12,r=3)
glyph('s','M78 64L65 71Q58 56 39 56C26 56 19 62 19 70C19 92 81 80 81 116C81 135 65 148 40 148C18 148 4 138 -2 123L12 116Q20 134 41 134Q64 134 64 118C64 95 3 108 3 71C3 54 18 42 40 42Q67 42 78 64Z',l=7.5,r=7.5)
glyph('t','M0 59V47Q19 40 21 19L33 17V44H61V59H33V112Q33 133 50 133Q57 133 63 130L67 144Q59 148 47 148Q16 148 16 114V59Z',l=4,r=4)
glyph('v','M0 44H18L50 126L81 44H99L58 146H41Z',l=3,r=3)
glyph('w','M0 44H18L41 123L66 44H82L107 123L130 44H148L116 146H99L74 68L49 146H32Z',l=3,r=3)
glyph('x','M0 44H20L46 82L72 44H92L56 94L94 146H74L46 107L18 146H-1L36 94Z',l=3,r=3)
glyph('y','M0 44H19L51 125L82 44H100L55 156Q39 197 4 188L6 173Q30 179 42 146Z',l=3,r=3)
glyph('z','M2 44H83V57L23 131H84V146H0V133L60 59H2Z',l=7,r=7)

# Uppercase
glyph('A','M0 146L55 4H74L130 146H111L97 109H32L18 146Z M38 93H91L64 23Z',l=3,r=3)
glyph('B','M0 4H54C83 4 99 19 99 41Q99 62 81 72C98 78 107 89 107 107Q107 146 59 146H0Z M18 20V65H53Q81 65 81 42Q81 20 53 20Z M18 80V130H58Q89 130 89 105Q89 80 58 80Z',l=14,r=9)
C='M132 41L117 49Q102 18 70 18C40 18 18 41 18 75C18 108 39 132 70 132C93 132 109 121 118 101L133 109C122 134 99 148 70 148C30 148 0 118 0 75C0 33 30 2 70 2C98 2 120 16 132 41Z'
glyph('C',C,l=9,r=7)
glyph('D','M0 4H45C93 4 122 31 122 75C122 118 93 146 45 146H0Z M18 20V130H45C82 130 104 110 104 75C104 40 82 20 45 20Z',l=14,r=9)
F='M0 146V4H93V20H18V67H85V83H18V146Z'
glyph('E',F,bar(0,130,95,16),l=14,r=9)
glyph('F',F,l=15,r=6)
glyph('G','M132 38L117 47Q102 18 70 18C40 18 18 41 18 75C18 109 40 132 71 132C100 132 118 114 120 89H71V73H138V81C138 121 111 148 71 148C30 148 0 118 0 75C0 33 30 2 70 2C98 2 120 15 132 38Z',l=9,r=9)
glyph('H',rect(18),rect(18,x=95),bar(10,66,92,16),l=14,r=14)
glyph('I',rect(18,x=16),rect(50,15),bar(0,131,50,15),l=9,r=9)
glyph('J','M0 104L17 100C19 120 28 132 46 132Q74 132 74 99V4H92V99C92 130 74 148 46 148Q7 148 0 104Z',l=4,r=14)
glyph('K','M0 4H18V76L87 4H110L52 66L114 146H92L40 78L18 100V146H0Z',l=15,r=3)
glyph('L',rect(18),bar(0,130,88,16),l=15,r=4)
glyph('M','M0 146V4H22L72 101L122 4H144V146H126V34L79 125H65L18 34V146Z',l=14,r=14)
glyph('N','M0 146V4H18L100 115V4H118V146H101L18 34V146Z',l=14,r=14)
O='M71 2C112 2 142 33 142 75C142 116 112 148 71 148C30 148 0 117 0 75C0 33 30 2 71 2Z M69 18C40 18 18 41 18 73C18 107 40 132 73 132C102 132 124 109 124 77C124 43 102 18 69 18Z'
glyph('O',O,l=9,r=9)
P='M0 146V4H54C87 4 106 22 106 49C106 77 86 94 54 94H18V146Z M18 20V78H53Q88 78 88 49Q88 20 53 20Z'
glyph('P',P,l=15,r=6)
glyph('Q','M71 2C112 2 142 33 142 75C142 107 125 132 99 143C119 150 126 165 145 156L150 170C116 185 107 148 70 148C30 148 0 117 0 75C0 33 30 2 71 2Z M69 18C40 18 18 41 18 73C18 107 40 132 73 132C102 132 124 109 124 77C124 43 102 18 69 18Z',l=9,r=1)
glyph('R',P,'M49 91L68 87L109 146H87Z',l=15,r=5)
glyph('S','M103 38L87 44Q79 18 51 18C33 18 21 26 21 40C21 75 106 55 106 107C106 132 86 148 54 148C25 148 4 134 -2 108L14 102Q23 132 54 132C75 132 88 123 88 109C88 73 3 94 3 41C3 18 22 2 51 2Q92 2 103 38Z',l=9,r=9)
glyph('T',rect(115,16),rect(18,x=48.5),l=3,r=3)
glyph('U','M0 4H18V90C18 117 32 132 57 132C82 132 96 117 96 90V4H114V90C114 126 93 148 57 148C22 148 0 126 0 90Z',l=12,r=12)
glyph('V','M0 4H19L64 124L109 4H128L73 146H55Z',l=3,r=3)
glyph('W','M0 4H19L51 118L85 4H102L136 118L168 4H187L145 146H127L93 33L60 146H42Z',l=4,r=4)
glyph('X','M0 4H22L60 60L99 4H120L71 74L122 146H100L60 88L20 146H-2L49 74Z',l=3,r=3)
glyph('Y','M0 4H21L63 72L105 4H125L72 89V146H54V89Z',l=3,r=3)
glyph('Z','M3 4H109V18L24 130H111V146H0V132L85 20H3Z',l=7,r=7)

# Proportional figures with separate, centered tabular forms
zero=oval(55,75,55,73,17.5,16)
glyph('0',zero)
glyph('zero.slash',zero,line(22,121,88,29,10))
glyph('1','M0 32L35 4H50V146H32V27L10 45Z',l=7,r=20)
glyph('2','M1 40Q13 2 53 2C81 2 99 19 99 44C99 62 88 76 70 91L25 130H101V146H1V131L58 80C74 66 81 57 81 44Q81 18 53 18Q27 18 17 46Z',l=8,r=9)
glyph('3','M4 4H96V18L55 61C83 60 103 76 103 103C103 130 81 148 51 148Q12 148 0 112L16 106Q25 132 51 132C71 132 85 120 85 103C85 79 64 72 35 77L30 65L74 20H4Z',l=7,r=10)
glyph('4','M0 96L68 4H88V94H108V110H88V146H71V110H0Z M19 94H71V24Z',l=6,r=6)
glyph('5','M14 4H95V20H28L22 62Q34 53 54 53C83 53 104 73 104 100C104 129 82 148 52 148Q14 148 1 113L17 107Q27 132 52 132C72 132 86 119 86 100C86 81 72 68 52 68Q33 68 21 82L4 77Z',l=7,r=9)
six='M101 32L86 39Q79 18 57 18C31 18 19 42 18 75Q32 54 58 54C86 54 106 73 106 100C106 128 85 148 55 148C20 148 0 121 0 77C0 31 22 2 57 2Q90 2 101 32Z M54 69C34 69 21 82 21 100C21 119 35 133 55 133C75 133 89 120 89 101C89 82 75 69 54 69Z'
glyph('6',six)
glyph('7','M0 4H100V17L41 146H21L80 20H0Z',l=6,r=6)
glyph('8','M54 2C82 2 101 18 101 41Q101 62 81 72Q108 83 108 107C108 132 86 148 54 148C22 148 0 132 0 107Q0 83 27 72Q7 62 7 41C7 18 26 2 54 2Z M54 17C37 17 25 27 25 41C25 55 36 65 54 65C72 65 83 55 83 41C83 27 71 17 54 17Z M54 80C33 80 18 90 18 106C18 122 32 133 54 133C76 133 90 122 90 106C90 90 75 80 54 80Z')
glyph('9',move(six,106,150,-1,-1))
S=shapes['S']
# Punctuation and typographic marks
add('.',dot(0,136,12),left=10,right=10)
comma='M4 176Q21 165 20 146C-9 153 -6 121 10 121Q27 121 27 143Q27 166 6 180Z'
add(',',comma,left=9,right=9)
add(':',dot(0,136,11),dot(0,66,11),left=12,right=12)
add(';',comma,dot(11,66,11),left=10,right=10)
drop='M-3 0H13L11 92H-1Z'
add("'",move(drop,0,3,1,.62),left=10,right=10)
add('"',move(drop,0,3,1,.62),move(drop,26,3,1,.62),left=10,right=10)
add('!',move(drop,0,1,1.16,1.09),dot(6,136,12),left=16,right=16)
glyph('?','M0 39C4 16 20 2 46 2C72 2 90 18 90 41C90 76 52 74 52 104H35C35 71 72 67 72 42Q72 18 46 18Q22 18 17 43Z',dot(43,136,12))
for a,b in [('!','¡'),('?','¿')]:add(b,move(shapes[a],0,198,-1,-1),left=9,right=9)
quote=move(comma,0,-118)
for a,b,p in [('’','”',quote),('‘','“',move(quote,27,66,-1,-1)),('‚','„',comma)]:
    add(a,p,left=7,right=7)
    add(b,p,move(p,33),left=7,right=7)
add('…',*[dot(i*47,136,11) for i in range(3)],left=12,right=12)
add('•',dot(0,88,21),left=12,right=12)
add('·',dot(0,93,11),left=10,right=10)
for a,w in [('-',52),('–',95),('—',190),('‑',52),('‐',52),('‒',94)]:add(a,bar(0,90,w,14 if w<70 else 12),left=8,right=8)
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
glyph('&','M102 146L88 131Q70 148 43 148C17 148 0 132 0 110Q0 86 31 69Q13 50 13 35C13 15 29 2 51 2C72 2 87 15 87 34Q87 55 55 72L87 107Q95 92 96 75H112Q111 100 98 119L124 146Z M45 61Q70 47 70 34Q70 17 51 17Q30 17 30 35Q30 46 45 61Z M41 80Q17 93 17 109Q17 133 44 133Q63 133 77 119Z')
add('@','M129 48L117 102Q112 124 125 124C142 124 154 101 154 73C154 39 129 14 91 14C45 14 15 50 15 94C15 134 45 161 86 161Q114 161 134 145L139 151Q119 170 84 170C37 170 3 139 3 94C3 45 42 6 91 6C134 6 165 34 165 73C165 112 142 132 120 132Q101 132 100 114Q84 133 67 133Q41 133 41 101C41 71 66 43 92 43Q109 43 113 56L116 48Z M108 73Q110 50 94 50C76 50 59 77 59 103Q59 122 73 122C90 122 104 99 108 73Z',left=8,right=8)
def ring(x,y,r,t=7):
    return piece(f'M{x-r} {y}a{r} {r} 0 1 0 {r*2} 0a{r} {r} 0 1 0 {-r*2} 0Z M{x-r+t} {y}a{r-t} {r-t} 0 1 0 {2*(r-t)} 0a{r-t} {r-t} 0 1 0 {-2*(r-t)} 0Z')
add('%',ring(31,36,32,13),ring(111,114,32,13),line(21,147,122,3,7),left=7,right=7)
add('‰',shapes['%'],ring(193,114,32,11),left=7,right=7)
add('°',ring(35,30,29,8),left=8,right=8)
for a,b in [('©','C'),('®','R')]:
    add(a,ring(0,75,74),move(shapes[b],-38,37,.5,.5),left=8,right=8)
add('™',move(shapes['T'],0,3,.4,.4),move(shapes['M'],57,3,.4,.4),left=6,right=6)
add('℠',move(shapes['S'],0,3,.4,.4),move(shapes['M'],49,3,.4,.4))
add('№',move(shapes['N'],0,0,.88,1),move(shapes['o'],134,-22,.59,.59),bar(136,78,58,7))
add('$',S,bar(61,-12,10,172),left=7,right=7)
add('¢',shapes['c'],line(60,29,36,168),left=8,right=8)
add('€',C,bar(-8,58,100,11),bar(-8,83,93,11),left=5,right=6)
glyph('£','M3 146V131Q23 119 23 95V87H5V73H23V49C23 19 40 2 69 2Q105 2 114 37L98 42Q91 18 69 18Q41 18 41 49V73H90V87H41V94Q41 117 27 130H114V146Z')
add('¥',shapes['Y'],bar(23,87,100,7),bar(23,106,100,7))
glyph('₹','M6 4H109L104 17H73Q84 26 86 40H109L104 53H86Q80 87 36 89L98 146H74L9 85V76Q61 78 68 53H2L7 40H68Q63 17 29 17H1Z',l=5,r=6)
add('¤',ring(0,81,46,10),*[line(35*i,81+32*k,53*i,81+50*k,9) for i in (-1,1) for k in (-1,1)])
add('¶','M100 3V8Q87 10 87 24V174H79V11H62V174H54V91Q1 90 1 45Q1 3 52 3Z')
add('§','M23 42Q12 33 12 24Q12 -2 46 -2Q77 -2 77 18C77 31 61 29 60 18Q59 4 44 4Q28 4 28 16C28 33 87 52 87 78Q87 99 65 110Q76 119 76 130Q76 155 42 155Q10 155 10 135C10 122 27 126 28 136Q29 149 44 149Q60 149 60 137C60 119 1 100 1 74Q1 54 23 42Z M28 46Q-1 69 60 106Q89 83 28 46Z',left=8,right=8)
add('†',bar(27,4,9,156),bar(0,44,63,10))
add('‡',shapes['†'],bar(4,111,63,10))
for c,ps in {
    '+':[bar(0,72,102,13),bar(44,28,13,101)],'−':[bar(0,72,102,13)],
    '=':[bar(0,58,102,12),bar(0,90,102,12)],'±':[bar(0,58,102,12),bar(46,12,10,101),bar(0,129,102,12)],
    '×':[line(10,38,91,119,10),line(91,38,10,119,10)],
    '÷':[bar(0,72,102,13),dot(51,43,8),dot(51,114,8)],
    '<':['M0 74L99 29V39L11 78L99 117V127L0 82Z'],
    '>':['M99 74L0 29V39L88 78L0 117V127L99 82Z'],
    '¬':[bar(0,61,102,12),bar(93,65,9,46)]}.items(): add(c,*ps,left=14,right=14)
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

import unicodedata as ud
glyph('ß','M0 146V48C0 18 15 2 43 2C67 2 83 17 83 38C83 62 59 71 59 72C75 78 95 88 95 111C95 135 78 148 54 148Q42 148 33 143L36 128Q45 133 54 133Q78 133 78 112C78 94 59 86 42 80V67Q66 52 66 38Q66 17 42 17Q17 17 17 47V146Z',l=14,r=9)
glyph('Æ','M0 146L80 4H187V20H112V67H179V83H112V130H190V146H94V109H41L20 146Z M50 93H94V17Z')
glyph('æ','M5 69Q16 42 47 42Q76 42 83 64Q97 42 121 42C152 42 171 66 168 100H87C89 122 103 134 123 134Q144 134 154 117L166 125Q153 148 122 148Q93 148 79 125Q65 148 35 148Q1 148 1 118Q1 90 41 85L70 81Q70 56 47 56Q28 56 20 75Z M70 94L44 98Q18 100 18 117Q18 134 39 134Q60 134 73 111Z M87 87H151Q149 56 120 56Q94 56 87 87Z')
glyph('Œ',move(shapes['D'],140,0,-1),move(shapes['E'],80))
glyph('œ',o,move(shapes['e'],78))
for c,ps in {'Ł':[shapes['L'],line(0,95,75,46,13)],'ł':[shapes['l'],line(0,95,49,57,12)],'Ø':[O,line(12,155,130,-5,11)],'ø':[o,line(6,153,97,37,10)],'Ð':[shapes['D'],bar(0,68,72,14)],'đ':[shapes['d'],bar(64,14,61,12)],'ħ':[shapes['h'],bar(4,14,65,12)],'Ħ':[shapes['H'],bar(0,29,143,12)],'Ŧ':[shapes['T'],bar(25,55,70,13)],'ŧ':[shapes['t'],bar(5,80,53,12)],'þ':[shapes['p'],bar(14,0,17,80)],'Þ':[bar(0,4,18,142),move(P,0,28,1,.8)],'µ':[shapes['u'],bar(13,102,17,86)],'ĳ':[shapes['i'],move(shapes['j'],51)],'Ĳ':[shapes['I'],move(shapes['J'],76)],'Ŀ':[shapes['L'],dot(80,72,10)],'ŀ':[shapes['l'],dot(58,73,10)]}.items():glyph(c,*ps)
glyph('Đ',shapes['Ð'])
glyph('ð','M16 6L30 -3Q100 35 100 93C100 126 80 148 50 148C21 148 0 126 0 98C0 69 21 47 48 47Q63 47 73 55Q61 30 16 6Z M50 62C31 62 17 77 17 98C17 118 31 133 51 133C70 133 83 118 83 98C83 76 69 62 50 62Z',line(15,41,78,7,10))
glyph('ĸ',bar(0,44,17,102),'M12 97L64 44H85L44 86L90 146H69L32 98L17 113Z')
glyph('ŉ',move(shapes['n'],23),move(quote,0,0,.76,.72))
glyph('ŋ',n,'M75 111H92V154Q92 195 50 189L52 174Q75 177 75 153Z')
glyph('Ŋ',shapes['N'],'M115 105H133V154Q133 195 90 189L92 174Q115 177 115 153Z')
glyph('ſ','M0 146V36Q0 -2 39 -2Q47 -2 53 0L50 15Q45 13 39 13Q17 13 17 36V146Z',l=14,r=1)
add('ª',move(shapes['a'],0,-27,.6,.6))
add('º',move(shapes['o'],0,-27,.6,.6))
for c,i in zip('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789'):add(c,move(shapes[i],0,1,.56,.56))
for c,a,b in [('¼','1','4'),('½','1','2'),('¾','3','4')]:
    add(c,move(shapes[a],0,1,.55,.55),line(23,146,117,3,6),move(shapes[b],87,65,.55,.55))
acute='M-16 31L1 2H21L-3 31Z'
hat='M-31 31L-9 3H9L31 31H14L0 15L-14 31Z'
acc={'́':acute,'̀':move(acute,0,0,-1),'̂':hat,'̌':move(hat,0,34,1,-1),
     '̈':union(dot(-19,16,10),dot(19,16,10)),'̇':dot(0,16,10),
     '̃':move(wave,-33,-37,.67,.67),'̄':bar(-29,14,58,11),
     '̆':'M-29 9H-24Q0 41 24 9H29Q25 38 0 38Q-25 38 -29 9Z',
     '̊':ring(0,15,17,8),'̋':union(move(acute,-17,0,.88),move(acute,10,0,.88)),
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
    if c in shapes or len(ud.normalize("NFD",c))!=2:continue
    a,b=ud.normalize("NFD",c)
    base=shapes[{'i':'ı','j':'ȷ'}.get(a,a)]
    x=centers[a]
    if b in '̧̨̦':
        if b=='̨': x+=advances[a]*.29
        if a=='g':accent=move(quote,x+10,40,-.62,-.62)
        else:accent=move(acc[b],x,0)
    elif b=='̌' and a in 'dlt':
        accent=move(quote,advances[a]-2,-1,.63,.68)
    else:
        accent=move(acc[b],x,-47 if a.isupper() or a in 'hkl' else 0)
    shapes[c]=union(base,accent)
    advances[c]=advances[a]+(12 if b=='̌' and a in 'dlt' else 0)
    bases[c]=a
for c in '‐‑':bases[c]='-'

add('.notdef','M0 3H98V146H0Z M10 13V136H88V13Z',left=10,right=10)
for digit in '0123456789':
    g=shapes[digit]
    shapes[digit+'.tab']=move(g,65-(g.bounds[0]+g.bounds[2])/2)
    advances[digit+'.tab']=130
glyph(chr(173),shapes['-'])
