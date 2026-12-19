import random, zlib, struct, sys
random.seed(173)
W,H=32,48
WALL=(46,46,50); FLR=(58,56,58)
img=[[WALL if y<40 else FLR for x in range(W)] for y in range(H)]
def put(x,y,c):
    if 0<=x<W and 0<=y<H: img[y][x]=c
def mix(c,d): return tuple(max(0,min(255,v+d)) for v in c)
def rect(x0,y0,x1,y1,c):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): put(x,y,c)
CON=(158,150,128)
def con(x0,x1,y):
    for x in range(x0,x1+1):
        d=12 if x<=x0+1 else (-20 if x>=x1-1 else 0)
        put(x,y,mix(CON,d+random.randint(-10,10)))
# floor tile seams
for x in range(W): put(x,40,(30,30,32)); 
for x in (6,18,29):
    for y in range(41,H): put(x,y,(44,42,44))
for y in (45,):
    for x in range(W): put(x,y,(44,42,44))
# dried blood stains / smears on floor (SCP-173's chamber)
BLD=(88,24,20); BLD2=(60,16,14)
for _ in range(70):
    x=random.randint(4,27); y=random.randint(41,47)
    put(x,y,random.choice([BLD,BLD2,BLD]))
for x in range(8,25): put(x,43,BLD2)
for x in range(10,15): put(x,44,BLD)
# shadow
rect(9,42,22,42,(30,30,32))
# legs (stocky, fused-looking) with rebar stubs
for y in range(32,42):
    con(11,14,y); con(17,20,y)
for y in range(40,42): con(10,14,y); con(17,21,y)
# torso: slanted, pillar-like
for y in range(18,33):
    s=(33-y)//7           # leans right going up
    con(10+s,21+s-(1 if y>26 else 0),y)
# arms: thin and long, left bent
for y in range(19,36): con(7,9,y)
for y in range(36,38): con(7,10,y)
for y in range(20,34): con(22,24,y)
for y in range(34,36): con(22,25,y)
# neck
for y in range(16,18): con(14,18,y)
# head: tall, lopsided, tilted right
for y in range(3,16):
    sh=(15-y)//4
    l=11+sh; r=21+sh-(1 if y<5 else 0)
    if y==3: l+=2; r-=2
    con(l,r,y)
# face
rect(13,7,14,10,(6,6,6)); rect(19,8,20,10,(6,6,6))   # empty black eyes, uneven
put(13,7,(60,56,48)); put(20,8,(60,56,48))
put(17,11,(70,62,52)); put(17,12,(70,62,52))              # crude nose slit
for x,y in [(13,14),(14,13),(15,14),(16,13),(17,14),(18,13),(19,14),(20,13)]:
    put(x,y,(30,20,18))                                       # jagged mouth
# Krylon spray paint
ORG=(214,120,42); RED=(176,52,36); TEAL=(52,128,140); YEL=(210,180,60)
for x in range(13,20):
    put(x,4,mix(ORG,random.randint(-10,10)))
for y in range(4,7): put(12,y,mix(RED,random.randint(-8,8))); put(20,y,mix(TEAL,random.randint(-8,8)))
for x in range(12,22): 
    if random.random()<.6: put(x,12,mix(ORG,random.randint(-12,12)))
for (x,y0,y1,c) in [(12,13,15,ORG),(15,19,28,TEAL),(18,18,24,ORG),(13,22,30,RED),(20,22,27,TEAL),(8,22,30,ORG),(23,24,31,RED),(12,33,38,TEAL),(18,33,37,ORG)]:
    for y in range(y0,y1+1):
        if random.random()<.85: put(x+((18-y)//10 if y<30 else 0),y,mix(c,random.randint(-12,12)))
for x,y in [(14,21),(15,21),(16,22),(17,22),(11,26),(12,26),(19,29),(20,29),(9,27),(10,27),(22,30),(21,30)]:
    put(x,y,mix(YEL if (x+y)%3==0 else ORG,random.randint(-10,10)))
# blood-brown stains on the torso & hands
for x,y in [(8,36),(9,36),(8,37),(23,35),(24,35),(14,30),(14,31),(16,32)]: put(x,y,BLD)
# cracks
for x,y in [(15,17),(16,18),(16,19)]: put(x,y,(84,76,64))
for x,y in [(19,5),(19,6),(20,7)]: put(x,y,(84,76,64))
# rebar protruding (rusty dark rods)
RB=(98,66,48); RB2=(70,46,34)
for i in range(6): put(24-i//2,19+i,RB if i%2 else RB2)     # from shoulder, angled out
for i in range(5): put(25+i//2,19-i,RB2); 
for i in range(4): put(11,41-i*0,RB); 
rect(13,38,13,40,RB2); rect(18,39,18,41,RB)
for i in range(4): put(26+i//2,24+i,RB)                     # from back/hip
# outline
out=[r[:] for r in img]
for y in range(H):
    for x in range(W):
        if img[y][x] in (WALL,FLR): continue
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny=x+dx,y+dy
            if 0<=nx<W and 0<=ny<H and img[ny][nx] in (WALL,FLR) and ny<42:
                out[ny][nx]=(10,10,12)
img=out
def png(path,s):
    raw=b''
    for row in img:
        raw+=(b'\x00'+b''.join(bytes(c)*s for c in row))*s
    def ch(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W*s,H*s,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b''))
png(sys.argv[1]+'/scp173_32px_x12.png',12)
png(sys.argv[1]+'/scp173_32px.png',1)
