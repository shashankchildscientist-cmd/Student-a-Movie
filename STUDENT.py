import pygame, math, random, sys, os, argparse
import numpy as np

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init(44100, -16, 2, 512)
SR = 44100

# ── COMMAND LINE ──────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="STUDENT — a film")
parser.add_argument("--scene", type=int, default=0,
                    help="Jump directly to scene index (0=title, 1=chapter I, ...)")
parser.add_argument("--list", action="store_true", help="List all scene indices and exit")
ARGS, _ = parser.parse_known_args()

# ── AUDIO SYNTHESIS ───────────────────────────────────────────────────
def _snd(arr):
    a = np.clip(np.array(arr, dtype=np.float32)*32767,-32767,32767).astype(np.int16)
    return pygame.sndarray.make_sound(np.column_stack((a,a)))

def _env(s, ak=0.01, rk=0.15):
    n=len(s); o=list(s); a=int(SR*ak); r=int(SR*rk)
    for i in range(min(a,n)): o[i]*=i/a
    for i in range(min(r,n)): o[n-1-i]*=i/r
    return o

def mk_alarm():
    n=int(SR*0.8); o=[]
    for i in range(n):
        t=i/SR; on=(int(t*8)%2==0)
        v=math.sin(2*math.pi*880*t)*0.6 if on else 0
        v+=math.sin(2*math.pi*1100*t)*0.3 if on else 0
        o.append(max(-1,min(1,v)))
    return _env(o,0.001,0.05)

def mk_chalk():
    n=int(SR*0.3); o=[]
    for i in range(n):
        t=i/SR; f=1200+200*math.sin(t*80)
        o.append(math.sin(2*math.pi*f*t)*random.uniform(0.3,0.7)*math.exp(-t*2))
    return _env(o,0.001,0.08)

def mk_pen():
    n=int(SR*0.15); o=[]
    for i in range(n):
        o.append(random.uniform(-1,1)*0.25*math.exp(-i/n*4))
    return _env(o,0.001,0.05)

def mk_heartbeat(rate=1.0):
    n=int(SR*0.55); o=[]
    for i in range(n):
        t=i/SR*rate
        b1=math.exp(-t*18)*math.sin(2*math.pi*55*t)*0.7
        b2=math.exp(-(t-0.18)**2*300)*math.sin(2*math.pi*48*(t-0.18))*0.5 if t>0.18 else 0
        o.append(max(-1,min(1,b1+b2)))
    return _env(o,0.001,0.12)

def mk_heartbeat_fast():
    """Faster, harder heartbeat for exam panic"""
    n=int(SR*0.4); o=[]
    for i in range(n):
        t=i/SR
        b1=math.exp(-t*25)*math.sin(2*math.pi*70*t)*0.9
        b2=math.exp(-(t-0.12)**2*500)*math.sin(2*math.pi*60*(t-0.12))*0.7 if t>0.12 else 0
        o.append(max(-1,min(1,b1+b2)))
    return _env(o,0.001,0.08)

def mk_crowd():
    n=int(SR*1.0); o=[]
    for i in range(n):
        t=i/SR
        v=sum(math.sin(2*math.pi*f*t)*0.08 for f in [80,120,160,200,240])
        v+=random.uniform(-0.1,0.1)
        o.append(max(-1,min(1,v)))
    return _env(o,0.05,0.2)

def mk_fan_hum():
    """Ceiling fan ambient loop"""
    n=int(SR*2.0); o=[]
    for i in range(n):
        t=i/SR
        v  = math.sin(2*math.pi*48*t)*0.18
        v += math.sin(2*math.pi*96*t)*0.08
        v += math.sin(2*math.pi*144*t)*0.04
        v += random.uniform(-0.02,0.02)
        o.append(max(-1,min(1,v)))
    return _env(o,0.1,0.1)

def mk_rain():
    """Rain on window — white noise burst"""
    n=int(SR*1.5); o=[]
    for i in range(n):
        t=i/SR
        v=random.uniform(-0.5,0.5)*0.55
        v+=math.sin(2*math.pi*800*t)*0.04*math.sin(t*3)
        o.append(max(-1,min(1,v)))
    return _env(o,0.15,0.15)

def mk_exam_breath():
    """Quiet exam hall — collective breathing"""
    n=int(SR*2.0); o=[]
    for i in range(n):
        t=i/SR
        v=random.uniform(-0.06,0.06)*(0.5+0.5*math.sin(t*0.8))
        o.append(v)
    return _env(o,0.2,0.2)

def mk_piano_sad(speed=1.0, minor_shift=0):
    """C minor arpeggio with variable speed and mood shift"""
    notes=[261.63+minor_shift, 311.13+minor_shift, 392.00+minor_shift, 261.63+minor_shift]
    n=int(SR*2.0); o=[]
    note_dur=0.5/speed
    for i in range(n):
        t=i/SR; ni=int(t/note_dur)%len(notes); nt=t%note_dur
        f=notes[ni]
        v=math.sin(2*math.pi*f*nt)*math.exp(-nt*3*speed)*0.5
        v+=math.sin(2*math.pi*f*2*nt)*math.exp(-nt*6*speed)*0.2
        o.append(max(-1,min(1,v)))
    return _env(o,0.02,0.3)

def mk_piano_resolve():
    """Gentle resolution — C major ending"""
    notes=[261.63, 329.63, 392.00, 523.25]; n=int(SR*3.0); o=[]
    for i in range(n):
        t=i/SR; ni=int(t/0.75)%len(notes); nt=t%0.75
        f=notes[ni]
        v=math.sin(2*math.pi*f*nt)*math.exp(-nt*2)*0.45
        v+=math.sin(2*math.pi*f*2*nt)*math.exp(-nt*4)*0.18
        o.append(max(-1,min(1,v)))
    return _env(o,0.02,0.4)

def mk_whoosh():
    n=int(SR*0.5); o=[]
    for i in range(n):
        t=i/SR; f=100+1800*(t/0.5)
        o.append(max(-1,min(1,math.sin(2*math.pi*f*t)*math.exp(-t*3)*0.45
                           +random.uniform(-1,1)*(1-t/0.5)**2*0.35)))
    return _env(o,0.005,0.12)

def mk_smash_cut():
    """Loud percussive hit for smash cut transition"""
    n=int(SR*0.2); o=[]
    for i in range(n):
        t=i/SR
        o.append(random.uniform(-1,1)*math.exp(-t*30)*0.9)
    return _env(o,0.001,0.05)

def mk_cash():
    n=int(SR*0.4); o=[]
    for i in range(n):
        t=i/SR
        o.append(math.sin(2*math.pi*1047*t)*math.exp(-t*8)*0.5
                +math.sin(2*math.pi*1319*t)*math.exp(-t*12)*0.3)
    return _env(o,0.001,0.1)

def mk_typing():
    n=int(SR*0.08); o=[]
    for i in range(n):
        o.append(random.uniform(-1,1)*0.4*math.exp(-i/n*8))
    return _env(o,0.001,0.02)

def mk_tiffin():
    """Soft metallic clink — tiffin box sliding on desk"""
    n=int(SR*0.3); o=[]
    for i in range(n):
        t=i/SR
        v=math.sin(2*math.pi*1800*t)*math.exp(-t*18)*0.4
        v+=math.sin(2*math.pi*2400*t)*math.exp(-t*22)*0.25
        v+=random.uniform(-0.05,0.05)*math.exp(-t*10)
        o.append(max(-1,min(1,v)))
    return _env(o,0.001,0.06)

_SFX={}
pygame.mixer.set_num_channels(32)
try:
    _SFX['alarm']       = _snd(mk_alarm())
    _SFX['chalk']       = _snd(mk_chalk())
    _SFX['pen']         = _snd(mk_pen())
    _SFX['heart']       = _snd(mk_heartbeat())
    _SFX['heart_fast']  = _snd(mk_heartbeat_fast())
    _SFX['crowd']       = _snd(mk_crowd())
    _SFX['fan']         = _snd(mk_fan_hum())
    _SFX['rain']        = _snd(mk_rain())
    _SFX['breath']      = _snd(mk_exam_breath())
    _SFX['piano']       = _snd(mk_piano_sad())
    _SFX['piano_slow']  = _snd(mk_piano_sad(speed=0.55))
    _SFX['piano_break'] = _snd(mk_piano_sad(speed=0.4, minor_shift=-8))
    _SFX['piano_resolve']= _snd(mk_piano_resolve())
    _SFX['whoosh']      = _snd(mk_whoosh())
    _SFX['smash']       = _snd(mk_smash_cut())
    _SFX['cash']        = _snd(mk_cash())
    _SFX['type']        = _snd(mk_typing())
    _SFX['tiffin']      = _snd(mk_tiffin())
except Exception as e: print(f"[SFX]{e}")

# Ambient loop channels
_AMBIENT_CH = {}
def ambient_start(name, vol=0.3, channel=15):
    s=_SFX.get(name)
    if not s: return
    ch = pygame.mixer.Channel(channel)
    ch.set_volume(vol)
    ch.play(s, loops=-1)
    _AMBIENT_CH[name] = ch

def ambient_stop(name):
    ch=_AMBIENT_CH.pop(name,None)
    if ch: ch.fadeout(800)

def ambient_stop_all():
    for name in list(_AMBIENT_CH.keys()):
        ambient_stop(name)

def sfx(n,v=1.0):
    s=_SFX.get(n)
    if s:
        try:
            ch=pygame.mixer.find_channel(True)
            if ch:
                ch.set_volume(min(1.0,max(0.0,v)))
                ch.play(s)
            else:
                s.set_volume(min(1.0,max(0.0,v))); s.play()
        except Exception: pass

# ── WINDOW ────────────────────────────────────────────────────────────
W,H=1280,720
screen=pygame.display.set_mode((W,H))
pygame.display.set_caption("STUDENT  —  a film  [v7]")
clock=pygame.time.Clock(); FPS=60

# ── PALETTE ───────────────────────────────────────────────────────────
BLACK   =(5,5,8)
OFFBLACK=(12,10,16)
DARKGRAY=(30,28,35)
MIDGRAY =(70,65,80)
GRAY    =(110,105,120)
CREAM   =(240,232,215)
WHITE   =(250,248,245)
CHAI    =(185,130,65)
CHAI2   =(220,170,95)
SAFFRON =(255,153,51)
GREEN_I =(19,136,8)
BLUE_I  =(0,56,168)
RED_EX  =(220,40,40)
YELLOW_H=(255,235,50)
PINK    =(230,90,140)
PURPLE  =(120,60,200)
NAVY    =(20,30,80)
SKY     =(135,200,235)
NIGHT   =(15,12,40)
TEAL    =(45,180,160)
ORANGE  =(240,120,30)
DIM_RED =(140,30,30)
GOLD    =(212,175,55)
SICKLY  =(80,110,60)   # coaching factory green

# ── FONTS ─────────────────────────────────────────────────────────────
def fnt(sz,bold=True):
    for n in ["Georgia","Palatino Linotype","Times New Roman","DejaVu Sans"]:
        try: return pygame.font.SysFont(n,sz,bold=bold)
        except: pass
    return pygame.font.Font(None,sz)
def mono(sz):
    for n in ["Courier New","Courier"]:
        try: return pygame.font.SysFont(n,sz,bold=False)
        except: pass
    return pygame.font.Font(None,sz)

F96=fnt(96); F72=fnt(72); F56=fnt(56); F48=fnt(48)
F36=fnt(36); F28=fnt(28); F22=fnt(22,False); F18=fnt(18,False)
F16=fnt(16,False); F14=fnt(14,False); F13=fnt(13,False)
FM=mono(18); FM2=mono(15); FM3=mono(13)

# ── HELPERS ───────────────────────────────────────────────────────────
def ca(a): return max(1,min(255,int(a)))
def lerp(a,b,t): return a+(b-a)*t
def clamp(v,lo,hi): return max(lo,min(hi,v))
def easeout(t): return 1-(1-t)**3
def easein(t): return t**3
def ease(t): return t*t*(3-2*t)
def easeout_elastic(t):
    if t==0: return 0
    if t==1: return 1
    c4=(2*math.pi)/3
    return 2**(-10*t)*math.sin((t*10-0.75)*c4)+1
def lc(a,b,t): return tuple(int(lerp(a[i],b[i],t)) for i in range(3))

def blit_c(surf,s,cx,cy): surf.blit(s,s.get_rect(center=(cx,cy)))
def txt(surf,text,font,color,cx,cy,alpha=255):
    s=font.render(text,True,color)
    if alpha<255: s.set_alpha(ca(alpha))
    blit_c(surf,s,cx,cy)
def txtl(surf,text,font,color,x,y,alpha=255):
    s=font.render(text,True,color)
    if alpha<255: s.set_alpha(ca(alpha))
    surf.blit(s,(x,y))
def txtr(surf,text,font,color,rx,y,alpha=255):
    s=font.render(text,True,color)
    if alpha<255: s.set_alpha(ca(alpha))
    surf.blit(s,(rx-s.get_width(),y))

def txt_bilingual(surf, hindi, eng, font_h, font_e, col_h, col_e, cx, cy, alpha=255):
    """Render hindi line + small English caption below it"""
    h=font_h.render(hindi,True,col_h); h.set_alpha(ca(alpha))
    blit_c(surf,h,cx,cy)
    if eng:
        e=font_e.render(eng,True,col_e); e.set_alpha(ca(alpha*0.6))
        blit_c(surf,e,cx,cy+h.get_height()+2)

LBAR=8

def letterbox(): pass

def scanlines(a=22):
    if not hasattr(scanlines,'_cache'): scanlines._cache={}
    if a not in scanlines._cache:
        s=pygame.Surface((W,H),pygame.SRCALPHA)
        for y in range(0,H,3):
            pygame.draw.line(s,(0,0,0,a),(0,y),(W,y))
        scanlines._cache[a]=s
    screen.blit(scanlines._cache[a],(0,0))

def vignette(strength=140):
    if not hasattr(vignette,'_cache'): vignette._cache={}
    if strength not in vignette._cache:
        v=pygame.Surface((W,H),pygame.SRCALPHA)
        arr=pygame.surfarray.pixels_alpha(v)
        cx=W/2; cy=H/2
        xs=np.arange(W,dtype=np.float32); ys=np.arange(H,dtype=np.float32)
        dx=((xs-cx)/(W*0.72))**2; dy=((ys-cy)/(H*0.72))**2
        dist2=dx[:,None]+dy[None,:]
        t_=np.clip(dist2,0,1)
        alpha=(strength*(t_**1.4)).clip(0,255).astype(np.uint8)
        arr[:]=alpha; del arr
        vignette._cache[strength]=v
    screen.blit(vignette._cache[strength],(0,0))

def film_grain(alpha=32):
    if not hasattr(film_grain,'_surf'):
        film_grain._surf=pygame.Surface((W,H),pygame.SRCALPHA)
    noise=np.random.randint(0,256,(H,W),dtype=np.uint8)
    bright=(noise>215); dark=(noise<40)
    a_arr=np.zeros((H,W),dtype=np.uint8)
    a_arr[bright]=np.clip(noise[bright]%(alpha+1),0,alpha)
    a_arr[dark]=np.clip(noise[dark]%(alpha//2+1),0,alpha//2)
    rgb=np.zeros((H,W,3),dtype=np.uint8)
    rgb[bright]=(255,250,235)
    rgb[dark]=(0,0,8)
    pygame.surfarray.blit_array(film_grain._surf,rgb.transpose(1,0,2))
    pygame.surfarray.pixels_alpha(film_grain._surf)[:]=a_arr.T
    screen.blit(film_grain._surf,(0,0))

def chromatic(shift=2):
    if not hasattr(chromatic,'_r'):
        chromatic._r=pygame.Surface((W,H),pygame.SRCALPHA); chromatic._r.fill((60,0,0,14))
        chromatic._b=pygame.Surface((W,H),pygame.SRCALPHA); chromatic._b.fill((0,0,60,14))
    screen.blit(chromatic._r,(-shift,0)); screen.blit(chromatic._b,(shift,0))

def color_grade(col, alpha):
    """Full-screen tinted wash for scene-specific color grading"""
    o=pygame.Surface((W,H),pygame.SRCALPHA); o.fill((*col,ca(alpha))); screen.blit(o,(0,0))

def dramatic_overlay(col,alpha):
    color_grade(col, alpha)

def dust():
    for _ in range(6):
        dx=random.randint(0,W); dy=random.randint(LBAR,H-LBAR)
        da=random.randint(6,28)
        sz=random.choice([1,1,1,2])
        ds=pygame.Surface((sz*2+2,sz*2+2),pygame.SRCALPHA)
        pygame.draw.circle(ds,(255,250,230,da),(sz,sz),sz)
        screen.blit(ds,(dx,dy))

def flicker(t,rate=0.015,strength=18):
    v=int(strength*abs(math.sin(t*rate+random.uniform(-0.1,0.1))))
    if v>2:
        fl=pygame.Surface((W,H),pygame.SRCALPHA); fl.fill((255,255,240,v))
        screen.blit(fl,(0,0))

def hint(t):
    a=int(45+30*math.sin(t*0.05))
    txt(screen,"SPACE  ·  CLICK  to advance",F13,(80,75,90),W//2,H-14,a)

def draw_stat_overlay(stat_text, sub_text, t, appear_t, duration=90):
    """Mid-scene stat card overlay"""
    if t < appear_t or t > appear_t+duration: return
    local_t = t - appear_t
    if local_t < 20: a = clamp(local_t*12, 0, 220)
    elif local_t > duration-20: a = clamp((duration-local_t)*12, 0, 220)
    else: a = 220
    card = pygame.Surface((560, 70), pygame.SRCALPHA)
    pygame.draw.rect(card, (8, 6, 14, ca(a*0.9)), (0,0,560,70), border_radius=6)
    pygame.draw.rect(card, (50,45,60, ca(a*0.6)), (0,0,560,70), 1, border_radius=6)
    ss = F22.render(stat_text, True, SAFFRON); ss.set_alpha(ca(a))
    card.blit(ss, (280-ss.get_width()//2, 8))
    se = F14.render(sub_text, True, MIDGRAY); se.set_alpha(ca(a*0.7))
    card.blit(se, (280-se.get_width()//2, 42))
    screen.blit(card, (W//2-280, 18))

# ── PARALLAX HELPER ───────────────────────────────────────────────────
class Parallax:
    """Two-layer parallax. Call update() each frame, draw_bg/draw_fg as needed."""
    def __init__(self, bg_surf, fg_surf, drift_x=0.0, drift_y=0.0):
        self.bg = bg_surf; self.fg = fg_surf
        self.x = 0.0; self.y = 0.0
        self.drift_x = drift_x; self.drift_y = drift_y

    def update(self, t):
        target_x = math.sin(t * 0.008) * self.drift_x
        target_y = math.sin(t * 0.006) * self.drift_y
        self.x += (target_x - self.x) * 0.04
        self.y += (target_y - self.y) * 0.04

    def draw(self, surf, layer='bg', ox=0, oy=0):
        s = self.bg if layer == 'bg' else self.fg
        if s: surf.blit(s, (int(self.x * (0.3 if layer=='bg' else 1.0))+ox,
                            int(self.y * (0.3 if layer=='bg' else 1.0))+oy))

# ── PARTICLES ─────────────────────────────────────────────────────────
class Particle:
    __slots__=['x','y','vx','vy','life','ml','col','sz','kind']
    def __init__(self,x,y,col=CHAI,kind='f',sz=None,spd=None):
        self.x,self.y=float(x),float(y)
        ang=random.uniform(0,math.tau); sp=spd or random.uniform(0.3,4)
        self.vx,self.vy=math.cos(ang)*sp,math.sin(ang)*sp
        self.ml=random.randint(30,110); self.life=self.ml
        self.col=col; self.sz=sz or random.uniform(1.5,5); self.kind=kind
    def tick(self):
        self.x+=self.vx; self.y+=self.vy
        if self.kind=='rise': self.vy-=0.03; self.vx*=0.98
        elif self.kind=='fall': self.vy+=0.05; self.vx*=0.99
        else: self.vy-=0.01
        self.life-=1
    def draw(self,surf):
        t=self.life/self.ml; a=int(240*t*t); sz=max(1,int(self.sz*t))
        s=pygame.Surface((sz*2+2,sz*2+2),pygame.SRCALPHA)
        pygame.draw.circle(s,(*self.col,a),(sz+1,sz+1),sz)
        surf.blit(s,(int(self.x)-sz-1,int(self.y)-sz-1))

class PS:
    def __init__(self): self.p=[]
    def emit(self,x,y,n=5,col=CHAI,kind='f',sz=None,spd=None):
        for _ in range(n): self.p.append(Particle(x,y,col,kind,sz,spd))
    def burst(self,x,y,n=35,col=CHAI,sm=2.0):
        for _ in range(n):
            p=Particle(x,y,col,'fall'); p.vx*=sm; p.vy*=sm; self.p.append(p)
    def tick(self,surf):
        for p in self.p[:]:
            p.tick(); p.draw(surf)
            if p.life<=0: self.p.remove(p)

ps=PS()

# ── ANIMATED RAIN ─────────────────────────────────────────────────────
class RainSystem:
    def __init__(self, n=80):
        self.drops = [(random.randint(0,W), random.uniform(0,H),
                       random.uniform(4,12), random.uniform(0.8,1.8)) for _ in range(n)]
    def update_draw(self, surf, alpha=120):
        new = []
        for x,y,spd,length in self.drops:
            y2 = y + spd
            nx = x + spd*0.3
            if y2 > H: y2 = random.uniform(-20,0); nx = random.randint(0,W)
            new.append((nx, y2, spd, length))
            drop_s = pygame.Surface((3, int(length*2)), pygame.SRCALPHA)
            pygame.draw.line(drop_s, (160,190,220, alpha), (1,0), (1, int(length*2)), 1)
            surf.blit(drop_s, (int(nx), int(y)))
        self.drops = new

# ── CEILING FAN ───────────────────────────────────────────────────────
class CeilingFan:
    def __init__(self, x, y, r=55):
        self.x=x; self.y=y; self.r=r; self.angle=0.0; self.speed=0.0
    def update(self, target_speed):
        self.speed += (target_speed - self.speed)*0.05
        self.angle = (self.angle + self.speed) % math.tau
    def draw(self, surf):
        cx,cy=self.x,self.y; r=self.r
        # rod
        pygame.draw.line(surf,(80,75,85),(cx,cy-30),(cx,cy),3)
        # hub cap
        pygame.draw.circle(surf,(70,65,80),(cx,cy),10)
        pygame.draw.circle(surf,(100,95,110),(cx,cy),7)
        # blades — draw 3 blades + ghost half-blades for motion blur illusion
        n_blades=3; n_ghosts=3
        for ghost in range(n_ghosts+1):
            ghost_ang = self.angle - ghost*(self.speed*1.8)
            ghost_alpha = 160 - ghost*40
            if ghost_alpha<=0: continue
            blade_surf=pygame.Surface((r*2+20,24),pygame.SRCALPHA)
            col=(55,50,62,ghost_alpha)
            pygame.draw.rect(blade_surf,col,(0,4,r*2+20,16),border_radius=5)
            for i in range(n_blades):
                ang=ghost_ang+i*(math.tau/n_blades)
                blade_img=pygame.transform.rotate(blade_surf, -math.degrees(ang))
                bw,bh=blade_img.get_size()
                # blade tips at distance r
                tip_x=cx+int(math.cos(ang)*r); tip_y=cy+int(math.sin(ang)*r)
                surf.blit(blade_img,(cx-bw//2,cy-bh//2))
        pygame.draw.circle(surf,(80,75,88),(cx,cy),6)

# ── TUBELIGHT FLICKER ─────────────────────────────────────────────────
class TubeLight:
    def __init__(self, x, y, w, h):
        self.x=x; self.y=y; self.w=w; self.h=h
        self.state=1.0; self.flicker_t=0; self.next_flicker=random.randint(120,400)
    def update(self, t):
        self.flicker_t+=1
        if self.flicker_t > self.next_flicker:
            self.state = random.choice([0.0,0.3,0.0,0.8,1.0,0.0,1.0])
            self.next_flicker = self.flicker_t + random.randint(2,8)
            if random.random()<0.1:
                self.next_flicker = self.flicker_t + random.randint(60,200)
    def draw(self, surf):
        col = (int(230*self.state), int(225*self.state), int(240*self.state))
        bg_col = (int(50*min(1,self.state+0.2)),) * 3
        pygame.draw.rect(surf, bg_col, (self.x, self.y, self.w, self.h+4))
        pygame.draw.rect(surf, col, (self.x+4, self.y+2, self.w-8, self.h))
        if self.state > 0.5:
            gs = pygame.Surface((self.w+80, 160), pygame.SRCALPHA)
            pygame.draw.ellipse(gs, (*col, ca(int(14*self.state))), (0,0,self.w+80,160))
            surf.blit(gs, (self.x-40, self.y))

# ── IMPROVED CHARACTER ART ────────────────────────────────────────────
def _thick_line(surf, col, p1, p2, w, shadow=True):
    """Draw a rounded capsule line (thick, anti-aliased look via circles at joints)."""
    x1,y1=int(p1[0]),int(p1[1]); x2,y2=int(p2[0]),int(p2[1])
    if shadow:
        sc=tuple(max(0,c-35) for c in col)
        pygame.draw.line(surf,sc,(x1+2,y1+3),(x2+2,y2+3),w)
    pygame.draw.line(surf,col,(x1,y1),(x2,y2),w)
    pygame.draw.circle(surf,col,(x1,y1),w//2)
    pygame.draw.circle(surf,col,(x2,y2),w//2)

def _shade(col, amt):
    return tuple(max(0,min(255,c+amt)) for c in col)

def draw_student_rig(surf, x, y, pose='neutral', t=0,
                     skin=(210,175,135), shirt=(60,80,120)):
    """
    Articulated student — improved character art.
    Larger scale, rounded limbs, shaded torso, expressive face.
    Pose: neutral, slumped, tense, collapsed, seated_floor, writing
    """
    tt = t * 0.04
    scale = 1.0   # tweak to change overall size

    # ── Pose parameters ──────────────────────────────────────────────
    if pose == 'slumped':
        breathe      = math.sin(tt*0.4)*1.0
        torso_lean   = 0.38
        head_nod     = 0.55          # forward nod angle
        shoulder_drop= 5
        arm_l        = (-0.3, 1.6)   # (upper_angle, lower_angle)
        arm_r        = ( 0.1, 1.9)
        leg_spread   = 0.08
    elif pose == 'tense':
        breathe      = math.sin(tt*1.4)*1.8
        torso_lean   = 0.04 + math.sin(tt*0.25)*0.03
        head_nod     = -0.05 + math.sin(tt*0.6)*0.05
        shoulder_drop= -3
        arm_l        = (-0.35+math.sin(tt*0.55)*0.10, 0.25)
        arm_r        = ( 0.30+math.sin(tt*0.55+1)*0.10, 0.30)
        leg_spread   = 0.05
    elif pose == 'collapsed':
        breathe      = math.sin(tt*0.25)*0.4
        torso_lean   = 1.0
        head_nod     = 1.2
        shoulder_drop= 14
        arm_l        = (1.5, 2.2)
        arm_r        = (1.1, 2.0)
        leg_spread   = 0.25
    elif pose == 'seated_floor':
        breathe      = math.sin(tt*0.35)*1.2
        torso_lean   = 0.18
        head_nod     = 0.10 + math.sin(tt*0.3)*0.06
        shoulder_drop= 2
        arm_l        = (0.55, 1.5)
        arm_r        = (0.45, 1.65)
        leg_spread   = 0.85  # knees up — handled separately
    elif pose == 'writing':
        breathe      = math.sin(tt*0.55)*1.0
        torso_lean   = 0.28
        head_nod     = 0.30
        shoulder_drop= 2
        wt           = math.sin(tt*2.0)
        arm_l        = (0.28, 1.0)
        arm_r        = (0.55+wt*0.14, 1.3+wt*0.10)
        leg_spread   = 0.0
    else:  # neutral
        breathe      = math.sin(tt*0.45)*2.0
        torso_lean   = 0.04
        head_nod     = math.sin(tt*0.22)*0.06
        shoulder_drop= 0
        arm_l        = (-0.12+math.sin(tt*0.38)*0.08, 0.22)
        arm_r        = ( 0.12+math.sin(tt*0.38+1)*0.08, 0.22)
        leg_spread   = 0.0

    # ── Skeleton geometry ─────────────────────────────────────────────
    S = scale
    # torso vector (from neck joint downward at torso_lean angle from vertical)
    cos_t = math.cos(torso_lean); sin_t = math.sin(torso_lean)
    TORSO_LEN = int(58*S)
    neck_x = x;  neck_y = int(y - breathe*0.5)
    hip_x  = int(neck_x + sin_t*TORSO_LEN)
    hip_y  = int(neck_y + cos_t*TORSO_LEN + breathe*0.4)
    shoulder_y = int(neck_y + shoulder_drop + breathe)
    lhip_x = hip_x - int(11*S); rhip_x = hip_x + int(11*S)

    UPPER_ARM = int(26*S); LOWER_ARM = int(22*S)
    UPPER_LEG = int(32*S); LOWER_LEG = int(28*S)

    # shoulder attachment point (top of torso)
    lsh_x = int(neck_x + sin_t*4 - int(14*S)); lsh_y = shoulder_y
    rsh_x = int(neck_x + sin_t*4 + int(14*S)); rsh_y = shoulder_y

    # ── Shadow ───────────────────────────────────────────────────────
    shad = pygame.Surface((60,14), pygame.SRCALPHA)
    pygame.draw.ellipse(shad,(0,0,0,35),(0,0,60,14))
    surf.blit(shad,(hip_x-30, hip_y+6))

    # ── Legs ─────────────────────────────────────────────────────────
    trouser = _shade(shirt,-20)
    shoe_col= (28,22,16)
    if pose == 'seated_floor':
        # bent knees (L-shape outward)
        kl_x=lhip_x-38; kl_y=hip_y+22; fl_x=lhip_x-12; fl_y=hip_y+52
        kr_x=rhip_x+38; kr_y=hip_y+22; fr_x=rhip_x+12; fr_y=hip_y+52
    else:
        ls = leg_spread
        kl_x=lhip_x-int(math.sin(ls)*UPPER_LEG)
        kl_y=hip_y+UPPER_LEG
        fl_x=kl_x+int(math.sin(ls*0.5)*6)
        fl_y=kl_y+LOWER_LEG
        kr_x=rhip_x+int(math.sin(ls)*UPPER_LEG)
        kr_y=hip_y+UPPER_LEG
        fr_x=kr_x-int(math.sin(ls*0.5)*4)
        fr_y=kr_y+LOWER_LEG

    _thick_line(surf,trouser,(lhip_x,hip_y),(kl_x,kl_y),8)
    _thick_line(surf,trouser,(kl_x,kl_y),(fl_x,fl_y),7)
    _thick_line(surf,trouser,(rhip_x,hip_y),(kr_x,kr_y),8)
    _thick_line(surf,trouser,(kr_x,kr_y),(fr_x,fr_y),7)
    # shoes
    pygame.draw.ellipse(surf,shoe_col,(fl_x-10,fl_y-3,20,9))
    pygame.draw.ellipse(surf,shoe_col,(fr_x-10,fr_y-3,20,9))

    # ── Torso ────────────────────────────────────────────────────────
    shirt_hi = _shade(shirt,18); shirt_lo = _shade(shirt,-18)
    torso_pts = [
        (lhip_x, hip_y),(rhip_x, hip_y),
        (rsh_x+int(6*S), shoulder_y),(lsh_x-int(6*S), shoulder_y)
    ]
    pygame.draw.polygon(surf, shirt, torso_pts)
    # simple highlight strip down left side
    pygame.draw.polygon(surf, shirt_hi, [
        (lhip_x, hip_y),(lhip_x+int(7*S), hip_y),
        (lsh_x-int(3*S)+int(7*S), shoulder_y),(lsh_x-int(3*S), shoulder_y)
    ])
    pygame.draw.polygon(surf, shirt_lo, [
        (rhip_x, hip_y),(rhip_x-int(7*S), hip_y),
        (rsh_x+int(3*S)-int(7*S), shoulder_y),(rsh_x+int(3*S), shoulder_y)
    ])

    # ── Arms ─────────────────────────────────────────────────────────
    skin_hi = _shade(skin,20); skin_lo = _shade(skin,-20)
    for is_left,(shx,shy,ua,la) in [
        (True, (lsh_x,lsh_y,arm_l[0],arm_l[1])),
        (False,(rsh_x,rsh_y,arm_r[0],arm_r[1]))
    ]:
        if is_left:
            ex = shx + int(math.cos(ua-1.25)*UPPER_ARM)
            ey = shy + int(math.sin(ua-1.25)*UPPER_ARM)+8
            hx = ex  + int(math.cos(la-0.85)*LOWER_ARM)
            hy = ey  + int(math.sin(la-0.85)*LOWER_ARM)+6
        else:
            ex = shx + int(math.cos(-ua+0.18)*UPPER_ARM)
            ey = shy + int(math.sin(-ua+0.18)*UPPER_ARM)+8
            hx = ex  + int(math.cos(-la+0.45)*LOWER_ARM)
            hy = ey  + int(math.sin(-la+0.45)*LOWER_ARM)+6
        _thick_line(surf,skin,(shx,shy),(ex,ey),6)
        _thick_line(surf,skin,(ex,ey),(hx,hy),5)
        pygame.draw.circle(surf,skin_hi,(hx,hy),4)  # hand

    # ── Head ─────────────────────────────────────────────────────────
    HEAD_R = int(20*S)
    # neck
    nk_ex = int(neck_x + math.sin(head_nod)*12)
    nk_ey = int(neck_y - HEAD_R + math.cos(head_nod)*4)
    _thick_line(surf,skin,(neck_x,shoulder_y),(nk_ex,nk_ey+HEAD_R),5,shadow=False)

    # head circle with shading
    hcx = nk_ex; hcy = int(neck_y - HEAD_R*0.6 + math.sin(head_nod)*12 - breathe*0.3)
    pygame.draw.circle(surf,skin_lo,(hcx,hcy),HEAD_R)
    pygame.draw.circle(surf,skin,(hcx-3,hcy-3),HEAD_R-2)
    pygame.draw.circle(surf,skin_hi,(hcx-5,hcy-5),HEAD_R-6)

    # ── Hair ──────────────────────────────────────────────────────────
    hair=(28,18,12)
    pygame.draw.ellipse(surf,hair,(hcx-HEAD_R,hcy-HEAD_R-4,HEAD_R*2,HEAD_R+4))
    # hair strands (simple)
    for hi in range(-3,4):
        hsx=hcx+hi*5; hsy=hcy-HEAD_R-4
        hlen=6+abs(hi)*2+random.randint(0,2)
        pygame.draw.line(surf,hair,(hsx,hsy),(hsx-1,hsy-hlen),2)

    # ── Face ──────────────────────────────────────────────────────────
    # eye params
    ex_off = int(6*S); ey_off = int(-3*S)
    eye_r = int(3.5*S)
    if pose == 'collapsed':
        # × eyes
        for ex3,ey3 in [(hcx-ex_off,hcy+ey_off),(hcx+ex_off-3,hcy+ey_off)]:
            pygame.draw.line(surf,(50,32,22),(ex3,ey3),(ex3+5,ey3+5),2)
            pygame.draw.line(surf,(50,32,22),(ex3+5,ey3),(ex3,ey3+5),2)
    elif pose == 'slumped':
        # half-closed/droopy eyes
        for ex3 in [hcx-ex_off, hcx+ex_off-3]:
            pygame.draw.circle(surf,(40,28,18),(ex3,hcy+ey_off),eye_r)
            pygame.draw.arc(surf,skin,pygame.Rect(ex3-eye_r,hcy+ey_off-eye_r,eye_r*2,eye_r*2),
                           0,math.pi,3)  # eyelid drooping
    elif pose == 'tense':
        # wide open eyes + furrowed brow
        for ex3,ep in [(hcx-ex_off,0),(hcx+ex_off-3,1)]:
            pygame.draw.circle(surf,(255,245,235),(ex3,hcy+ey_off),eye_r+1)
            pygame.draw.circle(surf,(30,20,15),(ex3,hcy+ey_off),eye_r-1)
            pygame.draw.circle(surf,(8,8,12),(ex3,hcy+ey_off),eye_r-3)
        # furrowed brows
        pygame.draw.line(surf,(50,32,22),(hcx-ex_off-4,hcy+ey_off-7),(hcx-ex_off+2,hcy+ey_off-5),2)
        pygame.draw.line(surf,(50,32,22),(hcx+ex_off-7,hcy+ey_off-5),(hcx+ex_off-1,hcy+ey_off-7),2)
    elif pose == 'writing':
        # focused, eyes slightly downcast
        for ex3 in [hcx-ex_off, hcx+ex_off-3]:
            pygame.draw.ellipse(surf,(40,28,18),(ex3-eye_r,hcy+ey_off,eye_r*2,int(eye_r*1.2)))
    else:  # neutral
        for ex3 in [hcx-ex_off, hcx+ex_off-3]:
            pygame.draw.circle(surf,(40,28,18),(ex3,hcy+ey_off),eye_r)
            pygame.draw.circle(surf,(15,12,18),(ex3,hcy+ey_off),eye_r-2)

    # mouth
    if pose == 'tense':
        pygame.draw.line(surf,(80,50,40),(hcx-5,hcy+6),(hcx+5,hcy+6),2)
    elif pose == 'collapsed':
        pygame.draw.arc(surf,(80,50,40),pygame.Rect(hcx-7,hcy+3,14,9),math.pi,math.tau,2)
    else:
        pygame.draw.arc(surf,(70,48,36),pygame.Rect(hcx-6,hcy+4,12,7),math.pi,math.tau,2)

    # dark circles under eyes (tiredness)
    if pose in ('slumped','collapsed','seated_floor','writing'):
        dc=(85,62,52)
        pygame.draw.ellipse(surf,(*dc,100) if hasattr(pygame,'SRCALPHA') else dc,
                           (hcx-ex_off-6,hcy+ey_off+2,12,5))
        pygame.draw.ellipse(surf,(*dc,100) if hasattr(pygame,'SRCALPHA') else dc,
                           (hcx+ex_off-9,hcy+ey_off+2,12,5))

    # bindi (small red dot on forehead — gender-neutral, cultural detail)
    # omitted to keep it clean

# ── SCENE BASE ────────────────────────────────────────────────────────
class Scene:
    def __init__(self): self.t=0; self.done=False
    def handle(self,ev):
        if ev.type==pygame.KEYDOWN and ev.key in(pygame.K_SPACE,pygame.K_RETURN):
            self.done=True
        if ev.type==pygame.MOUSEBUTTONDOWN: self.done=True

# ══════════════════════════════════════════════════════════════════════
# TRANSITIONS
# ══════════════════════════════════════════════════════════════════════
class Fade:
    """Classic fade to/from black. dur in frames."""
    def __init__(self,dur=16,col=(0,0,0)):
        self.t=0; self.dur=dur; self.done=False
        self._s=pygame.Surface((W,H)); self._s.fill(col)
    def draw(self):
        self.t+=1; h=self.dur//2
        a=ca(255*self.t/h) if self.t<=h else ca(255*(1-(self.t-h)/h))
        if self.t>self.dur: self.done=True; return
        self._s.set_alpha(a); screen.blit(self._s,(0,0))

class SmashCut:
    """Instant flash then cut — for exam day."""
    def __init__(self):
        self.t=0; self.done=False
        self._flash=pygame.Surface((W,H)); self._flash.fill((255,255,255))
    def draw(self):
        self.t+=1
        if self.t==1: sfx('smash', 0.8)
        if self.t<=4: self._flash.set_alpha(ca(255*(1-self.t/4))); screen.blit(self._flash,(0,0))
        if self.t>4: self.done=True

class SlowDissolve:
    """Very slow 60-frame dissolve — for epilogue."""
    def __init__(self):
        self.t=0; self.done=False
        self._s=pygame.Surface((W,H)); self._s.fill((5,5,10))
    def draw(self):
        self.t+=1; dur=60; h=dur//2
        a=ca(255*self.t/h) if self.t<=h else ca(255*(1-(self.t-h)/h))
        if self.t>dur: self.done=True; return
        self._s.set_alpha(a); screen.blit(self._s,(0,0))

class IrisWipe:
    """Iris close/open — for result day. Circles in from edges."""
    def __init__(self):
        self.t=0; self.done=False
        self._s=pygame.Surface((W,H),pygame.SRCALPHA)
    def draw(self):
        self.t+=1; dur=32; h=dur//2
        r_max = int(math.hypot(W,H)/2)+10
        if self.t<=h:
            r = int(r_max*(1-ease(self.t/h)))
        else:
            r = int(r_max*ease((self.t-h)/h))
        if self.t>dur: self.done=True; return
        self._s.fill((0,0,0,0))
        pygame.draw.circle(self._s,(0,0,0,255),(W//2,H//2),r_max)
        if r>0: pygame.draw.circle(self._s,(0,0,0,0),(W//2,H//2),r)
        screen.blit(self._s,(0,0))

# ── TRANSITION MAP ─────────────────────────────────────────────────────
# Maps scene index (after which this transition fires) to a factory fn
def make_transition(scene_idx):
    """Return the right transition object for advancing past scene_idx."""
    # scene indices of the actual action scenes (not chapter cards):
    # 0=title,1=ch1,2=5am,3=ch2,4=classroom,5=ch3,6=reportcard,
    # 7=ch4,8=coaching,9=ch5,10=3am,11=ch6,12=exam,13=ch7,14=result,
    # 15=ch8,16=call,17=ch9-friend,18=ch-edge,19=sceneedge,20=epilogue
    if scene_idx == 12:  # after exam chapter card -> smash cut into exam
        return SmashCut()
    elif scene_idx == 20:  # into epilogue
        return SlowDissolve()
    elif scene_idx == 14:  # result day
        return IrisWipe()
    else:
        return Fade(16)

# ══════════════════════════════════════════════════════════════════════
# SCENE 0  —  TITLE CARD
# ══════════════════════════════════════════════════════════════════════
class SceneTitle(Scene):
    def update(self):
        t=self.t; self.t+=1
        screen.fill((2,2,4))
        if t>10:
            amb_a=clamp((t-10)*0.4,0,30)
            dramatic_overlay((55,30,8),amb_a)
        a1=clamp((t-40)*2,0,255)
        if t>26:
            s=F96.render("STUDENT",True,WHITE); s.set_alpha(ca(a1))
            blit_c(screen,s,W//2,H//2-30)
            la=clamp((t-80)*5,0,180)
            pygame.draw.line(screen,(*CREAM,ca(la)),(W//2-160,H//2+32),(W//2+160,H//2+32),1)
        if t>61:
            a2=clamp((t-95)*2,0,160)
            txt(screen,"a short film about growing up in India",F22,GRAY,W//2,H//2+60,a2)
        if t>39:
            a4=clamp((t-60)*1.5,0,80)
            txt(screen,"dark humor  ·  emotional  ·  real  ·  ours",F13,(90,85,100),W//2,H-36,a4)
        if t>71:
            ap=clamp((t-110)*3,0,100)
            txtl(screen,"INDIA  /  2024",F13,(60,58,70),18,18,ap)
            txtr(screen,"a film by no one. and everyone.",F13,(60,58,70),W-18,18,ap)
        film_grain(28); chromatic(3); scanlines(20); vignette(140); dust(); letterbox()
        if t>35: hint(t)
        if t>91: self.done=True

# ══════════════════════════════════════════════════════════════════════
# SCENE 1  —  5 AM
# ══════════════════════════════════════════════════════════════════════
class Scene5AM(Scene):
    def __init__(self):
        super().__init__()
        self._alarm=False; self._stars=[(random.randint(0,W),random.randint(0,H//2),
                                          random.uniform(0.5,1.5)) for _ in range(200)]
        self.drool_x=None; self.hand_y=0; self.alarm_shake=0
        self._fan = CeilingFan(W//2, 30, r=60)
        # Parallax: bg=wall/window drifts slow, fg=desk/student drifts less
        self._parallax_x = 0.0

    def _draw_sleeping_student(self,t):
        # desk
        shake=int(self.alarm_shake)
        pygame.draw.rect(screen,(40,32,25),(W//2-200+shake,H//2+40,400,18),border_radius=3)
        pygame.draw.rect(screen,(30,22,15),(W//2-180+shake,H//2+58,360,100))
        # books
        for i,bc in enumerate([(60,50,80),(50,65,75),(70,55,60)]):
            pygame.draw.rect(screen,bc,(W//2-80+i*19+shake,H//2+20+i*2,90,22),border_radius=2)
        # notebook
        pygame.draw.rect(screen,(235,230,220),(W//2+60+shake,H//2+10,130,90),border_radius=2)
        for li in range(6):
            lx=W//2+68+shake; ly=H//2+22+li*12
            pygame.draw.line(screen,(180,175,165),(lx,ly),(lx+random.randint(60,100),ly),1)

        if self._alarm and t > 45:
            # Rigged figure: arms flailing awake
            pose = 'tense' if t < 80 else 'neutral'
            draw_student_rig(screen, W//2-60+shake, H//2-20, pose=pose, t=t)
        else:
            # sleeping head
            hx=W//2-60+shake; hy=H//2+25
            pygame.draw.circle(screen,(220,185,150),(hx,hy),38)
            pygame.draw.ellipse(screen,(40,28,20),(hx-38,hy-42,76,32))
            for i in range(-3,4):
                pygame.draw.line(screen,(40,28,20),(hx+i*8,hy-42),(hx+i*8-3,hy-55),3)
            pygame.draw.arc(screen,(60,40,30),pygame.Rect(hx-18,hy-10,16,10),0,math.pi,2)
            pygame.draw.arc(screen,(60,40,30),pygame.Rect(hx+2,hy-10,16,10),0,math.pi,2)
            drool_a=int(40+40*math.sin(t*0.05))
            drool_s=pygame.Surface((20,30),pygame.SRCALPHA)
            pygame.draw.ellipse(drool_s,(180,220,255,drool_a),(4,0,12,20))
            screen.blit(drool_s,(hx-8,hy+18))
            for i in range(3):
                za=ca(150-i*40) if t%90<60 else 0
                zsize=[F13,F16,F18][i]
                zt=((t//3)+i*13)%60; zy=hy-50-zt
                zx=hx+30+i*9+int(math.sin(zt*0.2)*8)
                if za>0: txt(screen,"z",zsize,GRAY,zx,zy,za)

        # alarm clock
        alarm_shake=int(self.alarm_shake)
        ax=W//2+160+alarm_shake; ay=H//2+30
        pygame.draw.circle(screen,(80,75,85),(ax,ay),22)
        pygame.draw.circle(screen,(200,195,210),(ax,ay),18)
        for mi in range(12):
            ang=mi*math.pi/6; mx=ax+int(14*math.cos(ang)); my=ay+int(14*math.sin(ang))
            pygame.draw.circle(screen,(60,55,70),(mx,my),1)
        pygame.draw.line(screen,(40,35,45),(ax,ay),(ax,ay-12),2)
        pygame.draw.line(screen,(40,35,45),(ax,ay),(ax+int(12*math.cos(-math.pi/2+5*math.pi/6)),
                                                      ay+int(12*math.sin(-math.pi/2+5*math.pi/6))),2)
        pygame.draw.circle(screen,(180,170,60),(ax-10,ay-22),6)
        pygame.draw.circle(screen,(180,170,60),(ax+10,ay-22),6)
        pygame.draw.line(screen,(100,95,110),(ax-4,ay-22),(ax-12,ay-22),2)
        pygame.draw.line(screen,(100,95,110),(ax+4,ay-22),(ax+12,ay-22),2)
        if self._alarm:
            for ri in range(4):
                rang=ri*math.pi/2+t*0.3; rl=10+ri*4
                rx2=ax+int(rl*math.cos(rang)); ry2=ay+int(rl*math.sin(rang))
                pygame.draw.circle(screen,YELLOW_H,(rx2,ry2),2)

    def update(self):
        t=self.t; self.t+=1

        # Parallax drift
        self._parallax_x += (math.sin(t*0.008)*18 - self._parallax_x)*0.03
        px = int(self._parallax_x)

        sky_frac=clamp(t*0.003,0,1)
        sky_top=lc((10,8,28),(22,18,52),sky_frac)
        sky_bot=lc((20,16,42),(35,28,65),sky_frac)
        sky_col=sky_bot
        if not hasattr(self,'_sky_frac') or abs(self._sky_frac-sky_frac)>0.005:
            _bg=pygame.Surface((W,H))
            _ys=np.arange(H,dtype=np.float32)/H
            _r=(sky_top[0]*(1-_ys)+sky_bot[0]*_ys).astype(np.uint8)
            _g=(sky_top[1]*(1-_ys)+sky_bot[1]*_ys).astype(np.uint8)
            _b=(sky_top[2]*(1-_ys)+sky_bot[2]*_ys).astype(np.uint8)
            _rgb=np.stack([_r,_g,_b],axis=-1)
            _rgb=np.broadcast_to(_rgb[:,None,:],(H,W,3)).copy()
            pygame.surfarray.blit_array(_bg,_rgb.transpose(1,0,2))
            self._sky_bg=_bg; self._sky_frac=sky_frac
        screen.blit(self._sky_bg,(0,0))

        # Ceiling fan — back layer, parallax slow
        self._fan.update(target_speed=0.05 if t>10 else 0.0)
        self._fan.draw(screen)

        if sky_frac>0.2:
            hg=pygame.Surface((W,H),pygame.SRCALPHA)
            hg_a=ca(clamp((sky_frac-0.2)*80,0,55))
            pygame.draw.ellipse(hg,(*lc((80,40,10),(255,160,60),sky_frac),hg_a),
                                (-200,H//2-80,W+400,300))
            screen.blit(hg,(0,0))

        star_alpha=ca(200*(1-sky_frac*3))
        for sx,sy,ssz in self._stars:
            if star_alpha>5:
                ss=pygame.Surface((int(ssz*2)+2,int(ssz*2)+2),pygame.SRCALPHA)
                pygame.draw.circle(ss,(255,255,240,star_alpha),(int(ssz)+1,int(ssz)+1),int(ssz)+1)
                screen.blit(ss,(int(sx)-int(ssz)-1,int(sy)-int(ssz)-1))

        moon_a=ca(200-t*1.5)
        if moon_a>10:
            pygame.draw.circle(screen,(*CREAM,moon_a),(W-120,80),32)
            pygame.draw.circle(screen,(*sky_col,moon_a),(W-110,74),26)

        # Window with parallax (bg layer drifts slower)
        wx=W//2-250+px//3; wy=80; ww=500; wh=280
        pygame.draw.rect(screen,(25,20,30),(wx,wy,ww,wh))
        pygame.draw.rect(screen,(40,35,45),(wx,wy,ww,wh),3)
        pygame.draw.line(screen,(40,35,45),(wx+ww//2,wy),(wx+ww//2,wy+wh),2)
        pygame.draw.line(screen,(40,35,45),(wx,wy+wh//2),(wx+ww,wy+wh//2),2)
        for wi in range(4):
            wx2=wx+5+(wi%2)*(ww//2+2); wy2=wy+5+(wi//2)*(wh//2+2)
            ww2=ww//2-7; wh2=wh//2-7
            win_sky=pygame.Surface((ww2,wh2)); win_sky.fill(sky_col)
            if wi==1 and moon_a>10:
                pygame.draw.circle(win_sky,(min(255,CREAM[0]),CREAM[1],CREAM[2]),(ww2-30,20),12)
                pygame.draw.circle(win_sky,sky_col,(ww2-26,16),9)
            screen.blit(win_sky,(wx2,wy2))

        pygame.draw.rect(screen,(15,12,20),(0,H//2-20,W,H//2+20+100))
        self._draw_sleeping_student(t)

        # Ambient: fan hum
        if t==5 and 'fan' not in _AMBIENT_CH:
            ambient_start('fan', vol=0.15, channel=15)

        time_a=clamp(t*5,0,220)
        txt(screen,"5:00 AM",F48,CHAI,W//2,H-90,time_a)
        if t>32:
            ta=clamp((t-50)*4,0,160)
            txt_bilingual(screen,"board exam is in 3 months","[bord imtehaan 3 mahine mein hai]",
                         F18,F13,MIDGRAY,(50,48,58),W//2,H-52,ta)

        if t==50:
            sfx('alarm',0.7); self._alarm=True
        if self._alarm:
            self.alarm_shake=int(8*math.sin(t*1.5))*(1 if t<150 else 0)
            if t<110:
                flash_str=ca(80*abs(math.sin((t-50)*1.2)))
                dramatic_overlay((180,0,0),flash_str)
            if t>45:
                shake=int(5*math.sin(t*1.1))
                aa=ca(210+40*abs(math.sin(t*0.12)))
                txt(screen,"WAKE UP.",F96,RED_EX,W//2+shake,H//2-60,aa)
                txt(screen,"WAKE  UP.",F36,(180,20,20),W//2-shake*2,H//2+50,aa//2)

        if 30<t<50:
            va=clamp((t-30)*8,0,150)
            txt_bilingual(screen,"5 minute aur...","[just 5 more minutes...]",F18,F13,(70,60,80),(45,43,52),W//2,H//2+75,va)
        if t>84:
            va2=clamp((t-130)*5,0,130)
            txt(screen,"(roz ka yahi haal hai)",F14,(60,55,70),W//2,H//2+95,va2)

        # Stat overlay
        draw_stat_overlay("1 in 3 students sleep < 6 hours during board prep",
                          "ASER Report 2023 · National Student Sleep Survey",
                          t, appear_t=70, duration=80)

        # Scene color grade: cold blue shift for 5am
        color_grade((5, 8, 30), 18)

        film_grain(30); chromatic(); scanlines(22); vignette(130); dust(); flicker(t,0.02,12); letterbox()
        if t>58: hint(t)

# ══════════════════════════════════════════════════════════════════════
# SCENE 2  —  THE CLASSROOM
# ══════════════════════════════════════════════════════════════════════
class SceneClassroom(Scene):
    def __init__(self):
        super().__init__()
        self._chalk_fired=set()
        self.equations=[
            "d²y/dx² + 2(dy/dx) + y = 0",
            "∫₀^∞ e^(-x²) dx = √π/2",
            "PV = nRT",
            "F = ma = -kx",
            "E = mc²   (but also: stress = ∞)",
            "sin²θ + cos²θ = 1",
            "ΔG = ΔH - TΔS",
        ]
        self.eq_appear=[30+i*18 for i in range(len(self.equations))]
        self.eq_alpha=[0]*len(self.equations)
        self.student_heads=[]
        for i in range(12):
            sx=120+i%6*190+random.randint(-15,15)
            sy=H//2+40+i//6*80+random.randint(-8,8)
            col_skin=random.choice([(220,180,140),(200,160,120),(180,140,100),(210,175,135)])
            asleep=(random.random()<0.55)
            self.student_heads.append((sx,sy,col_skin,asleep,random.uniform(0,math.tau)))
        self.teacher_x=W//2
        self._fan=CeilingFan(W//2+250, 35, r=50)
        self._tube_lights=[TubeLight(80+i*250, 0, 80, 6) for i in range(4)]
        self._rain=RainSystem(40)
        self._parallax_x=0.0
        self._ambient_started=False

    def _draw_board(self,t):
        bx=60; by=55; bw=W-120; bh=240
        pygame.draw.rect(screen,(20,55,35),(bx,by,bw,bh))
        pygame.draw.rect(screen,(30,70,45),(bx,by,bw,bh),3)
        for _ in range(80):
            lx=random.randint(bx,bx+bw); ly=random.randint(by,by+bh)
            pygame.draw.circle(screen,(25,60,38),(lx,ly),1)
        for i,(eq,start) in enumerate(zip(self.equations,self.eq_appear)):
            if t>start:
                self.eq_alpha[i]=min(self.eq_alpha[i]+8,200)
                if self.eq_alpha[i]<16 and i not in self._chalk_fired:
                    sfx('chalk',0.35); self._chalk_fired.add(i)
                row=i//2; col_n=i%2
                ex=bx+40+col_n*(bw//2); ey=by+28+row*55
                s=FM2.render(eq,True,(210,220,210)); s.set_alpha(ca(self.eq_alpha[i]))
                screen.blit(s,(ex,ey))
        if t>10:
            ha=clamp(t*8,0,180)
            s=F22.render("CLASS XII  BOARD EXAM PREPARATION  [DAY 247 of 300]",
                         True,(160,175,160)); s.set_alpha(ha)
            screen.blit(s,(bx+10,by+3))
        if t>16:
            dust_x=bx+30+((t*3)%(bw-60))
            for _ in range(3):
                ps.emit(dust_x,by+bh-10,1,(210,220,210),'rise',sz=1.5,spd=0.5)

    def _draw_teacher(self,t):
        """Custom teacher figure — faces the board (right), raises arm to point at it."""
        tx=W//2-295; ty=H//2-10
        skin=(185,148,110); sari=(90,60,130); hair=(25,15,10)

        breathe=math.sin(t*0.04)*1.5
        # pointer arm angle — oscillates pointing at board (upper-right direction)
        chalk_ang = -0.55 + math.sin(t*0.025)*0.18   # roughly pointing right+up toward board

        # Shadow
        shad=pygame.Surface((50,12),pygame.SRCALPHA)
        pygame.draw.ellipse(shad,(0,0,0,30),(0,0,50,12))
        screen.blit(shad,(tx-25,ty+68))

        # Legs / sari bottom
        pygame.draw.polygon(screen,sari,[(tx-14,ty+30),(tx+14,ty+30),(tx+10,ty+72),(tx-10,ty+72)])
        # sari border strip
        pygame.draw.line(screen,(180,140,60),(tx-14,ty+30),(tx-10,ty+72),2)
        pygame.draw.line(screen,(180,140,60),(tx+14,ty+30),(tx+10,ty+72),2)
        # feet
        pygame.draw.ellipse(screen,(28,20,14),(tx-14,ty+68,18,9))
        pygame.draw.ellipse(screen,(28,20,14),(tx-2,ty+68,18,9))

        # Torso (sari)
        pygame.draw.polygon(screen,sari,
            [(tx-14,ty+30),(tx+14,ty+30),(tx+12,ty-2+breathe),(tx-12,ty-2+breathe)])
        # sari drape highlight
        pygame.draw.line(screen,(110,75,155),(tx-8,ty+28),(tx-6,ty),(2))

        # LEFT arm — hanging naturally at side
        lsh=(tx-13,ty+breathe)
        lelbow=(tx-18,ty+22+breathe)
        lhand=(tx-16,ty+40+breathe)
        _thick_line(screen,skin,lsh,lelbow,6)
        _thick_line(screen,skin,lelbow,lhand,5)
        pygame.draw.circle(screen,_shade(skin,15),(int(lhand[0]),int(lhand[1])),4)

        # RIGHT arm — raised, pointing chalk at board (toward upper right)
        rsh=(tx+13,ty+breathe)
        UPPER=26; LOWER=22
        # elbow goes out to the right
        elbow_x=int(rsh[0]+math.cos(chalk_ang-0.6)*UPPER)
        elbow_y=int(rsh[1]+math.sin(chalk_ang-0.6)*UPPER)
        # forearm continues toward board
        hand_x=int(elbow_x+math.cos(chalk_ang)*LOWER)
        hand_y=int(elbow_y+math.sin(chalk_ang)*LOWER)
        _thick_line(screen,skin,rsh,(elbow_x,elbow_y),6)
        _thick_line(screen,skin,(elbow_x,elbow_y),(hand_x,hand_y),5)
        pygame.draw.circle(screen,_shade(skin,15),(hand_x,hand_y),4)
        # chalk stick — extends from hand toward board
        chalk_tip_x=int(hand_x+math.cos(chalk_ang)*22)
        chalk_tip_y=int(hand_y+math.sin(chalk_ang)*22)
        pygame.draw.line(screen,(210,210,200),(hand_x,hand_y),(chalk_tip_x,chalk_tip_y),3)
        pygame.draw.circle(screen,(235,230,215),(chalk_tip_x,chalk_tip_y),3)
        # chalk dust particles
        if t%4==0:
            for _ in range(2):
                dx=chalk_tip_x+random.randint(-4,4)
                dy=chalk_tip_y+random.randint(-4,4)
                ds=pygame.Surface((4,4),pygame.SRCALPHA)
                pygame.draw.circle(ds,(220,218,210,random.randint(60,140)),(2,2),2)
                screen.blit(ds,(dx,dy))

        # Head (facing right — offset slightly right)
        hcx=tx+5; hcy=int(ty-22+breathe)
        HEAD_R=18
        pygame.draw.circle(screen,_shade(skin,-15),(hcx,hcy),HEAD_R)
        pygame.draw.circle(screen,skin,(hcx-2,hcy-2),HEAD_R-2)
        pygame.draw.circle(screen,_shade(skin,18),(hcx-4,hcy-4),HEAD_R-6)
        # hair bun
        pygame.draw.ellipse(screen,hair,(hcx-HEAD_R,hcy-HEAD_R-3,HEAD_R*2,HEAD_R+4))
        pygame.draw.circle(screen,hair,(hcx+HEAD_R-4,hcy-8),7)  # bun
        # glasses (side profile — just one lens visible)
        pygame.draw.circle(screen,(60,55,70),(hcx+8,hcy-2),6,1)
        pygame.draw.line(screen,(60,55,70),(hcx+14,hcy-2),(hcx+HEAD_R+1,hcy-2),1)
        # eye (right-facing)
        pygame.draw.circle(screen,(30,20,15),(hcx+7,hcy-2),3)
        pygame.draw.circle(screen,(10,8,12),(hcx+7,hcy-2),1)
        # stern mouth
        pygame.draw.line(screen,(100,68,50),(hcx+4,hcy+7),(hcx+12,hcy+6),2)

        # Speech bubble
        if (t//60)%2==0 and t>40:
            speech_texts=["BOARD MEIN AAYEGA!","IMPORTANT QUESTION!","FOCUS! FOCUS!","DEKHO YAHAN!"]
            st=speech_texts[(t//60)%len(speech_texts)]
            ss=F14.render(st,True,OFFBLACK)
            bw=ss.get_width()+18; bh=28
            bubble=pygame.Surface((bw,bh),pygame.SRCALPHA)
            pygame.draw.rect(bubble,(242,238,225,225),(0,0,bw,bh),border_radius=6)
            pygame.draw.rect(bubble,(180,175,165,160),(0,0,bw,bh),1,border_radius=6)
            bubble.blit(ss,(9,6))
            screen.blit(bubble,(hcx-bw//2+20,hcy-bh-40))
            # tail pointing down-left toward teacher mouth
            pygame.draw.polygon(screen,(242,238,225),
                [(hcx+18,hcy-40),(hcx+28,hcy-40),(hcx+14,hcy-12)])

    def update(self):
        t=self.t; self.t+=1

        # Ambient: fan + chalk murmur
        if not self._ambient_started:
            ambient_start('fan', vol=0.12, channel=15)
            self._ambient_started=True

        # Parallax
        self._parallax_x += (math.sin(t*0.007)*12 - self._parallax_x)*0.025
        px=int(self._parallax_x)

        screen.fill((22,18,28))
        pygame.draw.rect(screen,(32,28,38),(0,H//2-60,W,H//2+60+80))

        # Ceiling fan (back layer, parallax slow)
        self._fan.update(target_speed=0.08)
        self._fan.draw(screen)

        # Tube lights with flicker
        for tl in self._tube_lights:
            tl.update(t); tl.draw(screen)

        # Rain on window (exterior) — faint
        win_overlay=pygame.Surface((W,H),pygame.SRCALPHA)
        self._rain.update_draw(win_overlay, alpha=35)
        screen.blit(win_overlay,(0,0))

        # Board
        self._draw_board(t)
        self._draw_teacher(t)

        # Desks and students
        for idx,(sx,sy,col_skin,asleep,phase) in enumerate(self.student_heads):
            # Desk surface
            pygame.draw.rect(screen,(50,42,32),(sx-35,sy+20,70,12),border_radius=2)
            pygame.draw.rect(screen,(38,30,22),(sx-28,sy+32,56,50))

            if idx == 3:
                # ── Featured student: properly SEATED, head-on-desk, daydreaming ──
                # shirt (stable color — no random per frame)
                shirt_col=(60,40,80)
                desk_top_y = sy+20  # y of desk surface

                # Torso: sitting upright-ish behind desk
                torso_top_y = desk_top_y - 38
                pygame.draw.polygon(screen, shirt_col, [
                    (sx-12, desk_top_y+2),
                    (sx+12, desk_top_y+2),
                    (sx+14, torso_top_y),
                    (sx-14, torso_top_y)
                ])

                # Arms folded on desk
                arm_y = desk_top_y + 3
                # left forearm
                pygame.draw.line(screen,col_skin,(sx-14,torso_top_y+8),(sx-28,arm_y),6)
                pygame.draw.line(screen,col_skin,(sx-28,arm_y),(sx-5,arm_y),6)
                pygame.draw.circle(screen,col_skin,(sx-5,arm_y),3)
                # right forearm
                pygame.draw.line(screen,col_skin,(sx+14,torso_top_y+8),(sx+8,arm_y),6)
                pygame.draw.line(screen,col_skin,(sx+8,arm_y),(sx+28,arm_y),6)
                pygame.draw.circle(screen,col_skin,(sx+28,arm_y),3)

                # Head resting on folded arms — turned to one side
                bob = math.sin(t*0.03+phase)*1.5
                head_cx = sx - 4
                head_cy = int(arm_y - 14 + bob)
                HEAD_R = 16
                pygame.draw.circle(screen,_shade(col_skin,-15),(head_cx,head_cy),HEAD_R)
                pygame.draw.circle(screen,col_skin,(head_cx-2,head_cy-1),HEAD_R-2)
                pygame.draw.circle(screen,_shade(col_skin,15),(head_cx-4,head_cy-3),HEAD_R-6)
                # hair
                pygame.draw.ellipse(screen,(30,18,12),(head_cx-HEAD_R,head_cy-HEAD_R-2,HEAD_R*2,HEAD_R+3))
                # closed eyes (sleeping/daydreaming)
                pygame.draw.arc(screen,(50,32,22),pygame.Rect(head_cx-10,head_cy-3,9,7),0,math.pi,2)
                pygame.draw.arc(screen,(50,32,22),pygame.Rect(head_cx+1,head_cy-3,9,7),0,math.pi,2)
                # tiny smile
                pygame.draw.arc(screen,(70,48,36),pygame.Rect(head_cx-5,head_cy+4,10,6),math.pi,math.tau,2)
                # dark circles
                pygame.draw.ellipse(screen,(85,62,52),(head_cx-10,head_cy,9,4))
                pygame.draw.ellipse(screen,(85,62,52),(head_cx+1,head_cy,9,4))

                # Dream bubble above head
                dream_a=clamp((t-65)*4,0,185)
                if dream_a>5:
                    # bubble chain (small circles rising)
                    for bi,bs in enumerate([3,4,5]):
                        bx=head_cx+18+bi*3; by=head_cy-22-bi*10
                        ds2=pygame.Surface((bs*2+2,bs*2+2),pygame.SRCALPHA)
                        pygame.draw.circle(ds2,(240,235,220,ca(dream_a*0.7)),(bs+1,bs+1),bs)
                        screen.blit(ds2,(bx-bs-1,by-bs-1))
                    # main oval bubble
                    dream=pygame.Surface((100,58),pygame.SRCALPHA)
                    pygame.draw.ellipse(dream,(240,235,220,ca(dream_a)),(0,0,100,58))
                    pygame.draw.ellipse(dream,(180,175,165,ca(dream_a*0.5)),(0,0,100,58),2)
                    # cricket bat icon — simple
                    pygame.draw.line(dream,(80,55,30),(50,28),(50,10),4)
                    pygame.draw.ellipse(dream,(100,70,40),(42,8,16,10))
                    ds_text=F13.render("cricket...",True,(40,35,50)); ds_text.set_alpha(ca(dream_a))
                    dream.blit(ds_text,(50-ds_text.get_width()//2,38))
                    screen.blit(dream,(head_cx-15,head_cy-90))

            else:
                # Regular students — simple circle heads with desk shirt
                shirt_cols=[(80,50,120),(120,50,50),(50,80,60)]
                pygame.draw.rect(screen,shirt_cols[idx%3],(sx-25,sy+10,50,22),border_radius=2)
                bob=int(4*math.sin(t*0.04+phase)) if asleep else 0
                pygame.draw.circle(screen,col_skin,(sx,sy+bob),18)
                pygame.draw.ellipse(screen,(35,25,20),(sx-18,sy-20+bob,36,18))
                if asleep:
                    pygame.draw.arc(screen,(50,35,25),pygame.Rect(sx-12,sy-8+bob,14,10),0,math.pi,2)
                    pygame.draw.arc(screen,(50,35,25),pygame.Rect(sx+2,sy-8+bob,14,10),0,math.pi,2)
                    if t%70<45:
                        za=ca(120+80*math.sin(t*0.08+phase))
                        txt(screen,"zzz",F13,GRAY,sx+28,sy-22+bob,za)
                else:
                    pygame.draw.circle(screen,(50,40,30),(sx-6,sy-4+bob),4)
                    pygame.draw.circle(screen,(50,40,30),(sx+6,sy-4+bob),4)
                    pygame.draw.circle(screen,(20,15,25),(sx-6,sy-4+bob),2)
                    pygame.draw.circle(screen,(20,15,25),(sx+6,sy-4+bob),2)
                    pygame.draw.line(screen,(70,55,45),(sx-5,sy+7+bob),(sx+5,sy+7+bob),1)

        # Clock
        cx2=W-70+px//2; cy2=90
        pygame.draw.circle(screen,(60,55,65),(cx2,cy2),30)
        pygame.draw.circle(screen,(180,175,185),(cx2,cy2),26)
        hour_ang=-math.pi/2+(t*0.0005)
        min_ang=-math.pi/2+(t*0.006)
        pygame.draw.line(screen,(40,35,45),(cx2,cy2),(cx2+int(16*math.cos(hour_ang)),cy2+int(16*math.sin(hour_ang))),3)
        pygame.draw.line(screen,(40,35,45),(cx2,cy2),(cx2+int(22*math.cos(min_ang)),cy2+int(22*math.sin(min_ang))),2)
        pygame.draw.circle(screen,(40,35,45),(cx2,cy2),3)

        # Motivational poster
        poster=pygame.Surface((130,70),pygame.SRCALPHA)
        pygame.draw.rect(poster,(50,70,45,210),(0,0,130,70))
        pygame.draw.rect(poster,(80,110,75,180),(0,0,130,70),2)
        s1=F13.render("HARDWORK",True,(180,200,175)); poster.blit(s1,(65-s1.get_width()//2,8))
        s2=F13.render("BEATS TALENT",True,(180,200,175)); poster.blit(s2,(65-s2.get_width()//2,26))
        s3=F13.render("(we hope)",True,(120,145,115)); poster.blit(s3,(65-s3.get_width()//2,46))
        screen.blit(poster,(35+px//3,H//2-85))

        if t<40:
            oa=ca(255-t*6)
            pygame.draw.rect(screen,(0,0,0,oa),(0,0,W,H)) if oa>5 else None

        # Stat overlay
        draw_stat_overlay("Only 7% of JEE aspirants clear the exam",
                          "JEE Advanced 2023 data · IIT Joint Admission Board",
                          t, appear_t=100, duration=85)

        # Color grade: slight warm fade (daytime classroom)
        color_grade((20,15,0), 12)

        film_grain(28); chromatic(2); scanlines(22); vignette(130); dust(); letterbox()
        if t>65: hint(t)
        class_thoughts=["kab khatam hoga yeh period","bhaiya ne kaha formula yaad karo","aaj bhi samjha nahi","9 baj gaye. 3 aur ghante."]
        cti=(t//80)%len(class_thoughts)
        cphase=t%80
        if 10<cphase<70:
            cfa=clamp(cphase*7,0,120) if cphase<20 else clamp((70-cphase)*5,0,120)
            ts_inner=F13.render(f"✦ {class_thoughts[cti]}",True,lc((60,55,75),(80,100,120),cphase/70))
            ts_inner.set_alpha(ca(cfa))
            screen.blit(ts_inner,(18,H-36))

# ══════════════════════════════════════════════════════════════════════
# SCENE 3  —  THE REPORT CARD
# ══════════════════════════════════════════════════════════════════════
class SceneReportCard(Scene):
    def __init__(self):
        super().__init__()
        self.scores=[
            ("Physics",      "94/100",  False),
            ("Chemistry",    "89/100",  False),
            ("Mathematics",  "91/100",  False),
            ("English",      "88/100",  False),
            ("Biology",      "93/100",  False),
            ("TOTAL",        "455/500", False),
            ("PERCENTAGE",   "91%",     False),
        ]
        self.appear=[30+i*11 for i in range(len(self.scores))]
        self.alphas=[0]*len(self.scores)
        self._pen=set(); self._cash=False
        self._parallax_x=0.0

    def _draw_table_scene(self,t):
        pygame.draw.rect(screen,(55,42,28),(W//2-300,H//2+60,600,20),border_radius=3)
        pygame.draw.rect(screen,(40,30,18),(W//2-280,H//2+80,560,120))
        for cx3,cy3 in [(W//2-240,H//2+50),(W//2+200,H//2+50)]:
            pygame.draw.rect(screen,CHAI,(cx3-12,cy3-5,24,22),border_radius=3)
            pygame.draw.rect(screen,(50,35,20),(cx3-14,cy3+17,28,5),border_radius=2)
            pygame.draw.ellipse(screen,CHAI,(cx3-12,cy3-8,24,8))
            for si in range(2):
                sa=ca(60+40*math.sin(t*0.05+si))
                sy=cy3-15-((t*0.5+si*15)%25)
                ss=pygame.Surface((8,8),pygame.SRCALPHA)
                pygame.draw.circle(ss,(*CHAI2,sa),(4,4),2)
                screen.blit(ss,(cx3-4+si*6,int(sy)))

        # Parent silhouettes with rigged arms pointing
        for px2,flip,pose in [(W//2-260,False,'tense'),(W//2+260,True,'tense')]:
            sc2=-1 if flip else 1
            pygame.draw.ellipse(screen,(35,28,22),(px2-20,H//2-10,40,55))
            pygame.draw.circle(screen,(175,140,105),(px2,H//2-30),22)
            if not flip:
                pygame.draw.ellipse(screen,(30,20,15),(px2-22,H//2-52,44,22))
            else:
                pygame.draw.circle(screen,(30,20,15),(px2,H//2-50),12)
                pygame.draw.ellipse(screen,(30,20,15),(px2-22,H//2-52,44,18))
            if t>52:
                # Pointing arm — animated
                ang=-0.3*sc2+math.sin(t*0.05)*0.08
                pygame.draw.line(screen,(175,140,105),(px2,H//2-5),
                                 (px2+sc2*50,H//2+30),5)
                pygame.draw.line(screen,(175,140,105),(px2+sc2*50,H//2+30),
                                 (px2+sc2*70+int(sc2*15*math.sin(t*0.06)),H//2+20),4)

    def update(self):
        t=self.t; self.t+=1

        # Parallax
        self._parallax_x += (math.sin(t*0.006)*10 - self._parallax_x)*0.025
        px=int(self._parallax_x)

        screen.fill((18,14,22))
        warm=pygame.Surface((W,H),pygame.SRCALPHA)
        pygame.draw.circle(warm,(255,200,100,15),(W//2,H//2-100),450)
        screen.blit(warm,(0,0))

        # Bare bulb
        pygame.draw.line(screen,(100,90,80),(W//2+px//3,0),(W//2+px//3,H//2-180),2)
        blink=1 if t%120<118 else 0
        pygame.draw.circle(screen,(250,240,190) if blink else (80,70,60),(W//2+px//3,H//2-180),12)
        if blink:
            lg2=pygame.Surface((W,H),pygame.SRCALPHA)
            pygame.draw.circle(lg2,(255,220,150,12),(W//2,H//2-180),350)
            screen.blit(lg2,(0,0))

        self._draw_table_scene(t)

        # Report card
        card_x=W//2-160; card_y=H//2-50; card_w=320; card_h=220
        card=pygame.Surface((card_w,card_h),pygame.SRCALPHA)
        card.fill((248,244,235,235))
        pygame.draw.rect(card,(BLUE_I[0],BLUE_I[1],BLUE_I[2],200),(0,0,card_w,32))
        hs=F14.render("CENTRAL BOARD OF SECONDARY EDUCATION",True,WHITE)
        card.blit(hs,(card_w//2-hs.get_width()//2,7))
        pygame.draw.line(card,(180,170,155),(10,38),(card_w-10,38),1)
        screen.blit(card,(card_x,card_y))

        for i,(sub,score,_) in enumerate(self.scores):
            if t>self.appear[i]:
                self.alphas[i]=min(self.alphas[i]+18,255)
                if self.alphas[i]<20 and i not in self._pen:
                    sfx('pen',0.4); self._pen.add(i)
            a=self.alphas[i]
            if a<5: continue
            ry=card_y+46+i*14
            is_total=(i>=5)
            col=OFFBLACK if not is_total else RED_EX
            font=F16 if not is_total else F18
            ls=font.render(sub,True,col); ls.set_alpha(a)
            screen.blit(ls,(card_x+14,ry))
            rs=font.render(score,True,col); rs.set_alpha(a)
            screen.blit(rs,(card_x+card_w-rs.get_width()-14,ry))
            if not is_total:
                pygame.draw.line(screen,(*MIDGRAY,ca(a//2)),
                                 (card_x+14,ry+16),(card_x+card_w-14,ry+16),1)

        if t>120 and self.alphas[5]>50:
            ca2=ca(min((t-120)*8,180))
            for r in range(22,16,-2):
                pygame.draw.ellipse(screen,(*RED_EX,ca2//3),
                    (card_x+card_w-90,card_y+46+5*22-6,78,24),r//6+1)
            pygame.draw.ellipse(screen,(*RED_EX,ca2),
                (card_x+card_w-90,card_y+46+5*22-6,78,24),2)

        if t>91:
            lines=["91% mein IIT nahi hoga.",
                   "Sharma ji ke bete ko 97 aaye.",
                   "Kya kar rahe the poore saal?"]
            li=(t-140)//55
            if 0<=li<len(lines):
                pa=clamp(((t-140)%55)*8,0,210)
                bubble=pygame.Surface((320,38),pygame.SRCALPHA)
                pygame.draw.rect(bubble,(240,235,220,210),(0,0,320,38),border_radius=6)
                bs=F16.render(lines[li],True,OFFBLACK)
                bubble.blit(bs,(160-bs.get_width()//2,8))
                screen.blit(bubble,(W//2-160,H//2-130))
                pygame.draw.polygon(screen,(240,235,220),
                                    [(W//2-260+80,H//2-92),(W//2-260+70,H//2-92),(W//2-245,H//2-100)])
                # English caption for Hindi lines
                engl=["[91% won't get you IIT.",
                      "[Sharma ji's son got 97.",
                      "[What were you doing all year?"]
                if li<len(engl):
                    es=F13.render(engl[li]+"]",True,(70,65,80)); es.set_alpha(120)
                    screen.blit(es,(W//2-es.get_width()//2,H//2-90))

        # Student — rigged, slumping
        slump_prog=clamp((t-100)/60, 0, 1)
        sy2=H//2+45
        draw_student_rig(screen, W//2, int(sy2-slump_prog*15), pose='slumped', t=t)

        if t>80 and not self._cash: sfx('cash',0.5); self._cash=True

        if t>97:
            shame_a=clamp((t-150)*1.2,0,40)
            dramatic_overlay((60,0,0),shame_a)

        # Color grade: warm amber kitchen
        color_grade((30, 15, 0), 20)

        film_grain(26); chromatic(2); scanlines(22); vignette(135); dust(); letterbox()
        if t>35: hint(t)
        if t>91: self.done=True

# ══════════════════════════════════════════════════════════════════════
# SCENE 4  —  THE COACHING FACTORY
# ══════════════════════════════════════════════════════════════════════
class SceneCoaching(Scene):
    def __init__(self):
        super().__init__()
        # 5 columns × 5 rows = 25 students
        self.students=[]
        random.seed(42)
        shirt_cols=[(60,80,120),(80,50,100),(50,90,60),(100,60,50),(70,70,110),(90,80,40),(50,60,80)]
        for i in range(25):
            col_n=i%5; row=i//5
            sx=140+col_n*230; sy=130+row*100
            skin=random.choice([(220,182,140),(202,162,122),(186,146,112),(175,135,105)])
            shirt=shirt_cols[i%len(shirt_cols)]
            rank=str(random.randint(200,14800))
            phase=random.uniform(0,math.tau)
            asleep=random.random()>0.45
            self.students.append({'x':sx,'y':sy,'skin':skin,'shirt':shirt,'rank':rank,
                                   'phase':phase,'asleep':asleep,'alpha':0})
        random.seed()  # un-seed
        self.conveyor_offset=0.0
        self._fan=CeilingFan(W//4, 55, r=50)
        self._fan2=CeilingFan(3*W//4, 55, r=50)
        self._ambient_started=False
        self._spotlight_x=W//2
        self._ticker_x=float(W)
        self._smash=False

    def _draw_student_card(self, s, t):
        """Better student figure: proper head+torso+arms, seated at a tiny desk."""
        x=s['x']; y=s['y']; skin=s['skin']; shirt=s['shirt']
        phase=s['phase']; asleep=s['asleep']; alpha=s['alpha']
        if alpha<5: return

        bob=int(3*math.sin(t*0.025+phase)) if asleep else 0

        # Tiny desk
        desk_col=(48,36,24)
        pygame.draw.rect(screen,desk_col,(x-22,y+22,44,10),border_radius=2)
        pygame.draw.rect(screen,(36,26,16),(x-18,y+32,36,22))

        # Torso (visible above desk)
        torso_hi=_shade(shirt,15); torso_lo=_shade(shirt,-15)
        pygame.draw.polygon(screen,shirt,[(x-10,y+22),(x+10,y+22),(x+12,y+bob),(x-12,y+bob)])
        pygame.draw.line(screen,torso_hi,(x-8,y+20),(x-8,y+bob+2),2)

        if asleep:
            # Arms folded on desk, head resting
            pygame.draw.line(screen,skin,(x-12,y+bob+6),(x-18,y+22),5)
            pygame.draw.line(screen,skin,(x-18,y+22),(x+8,y+22),5)
            pygame.draw.line(screen,skin,(x+12,y+bob+6),(x+8,y+22),5)
            # Head tilted down on arms
            hcx=x-3; hcy=int(y+bob-8)
            pygame.draw.circle(screen,_shade(skin,-12),(hcx,hcy),13)
            pygame.draw.circle(screen,skin,(hcx-1,hcy-1),12)
            pygame.draw.ellipse(screen,(28,16,10),(hcx-13,hcy-14,26,11))
            # closed eyes (lines)
            pygame.draw.line(screen,(50,32,22),(hcx-8,hcy-1),(hcx-3,hcy),2)
            pygame.draw.line(screen,(50,32,22),(hcx+2,hcy-1),(hcx+7,hcy),2)
            # zzz
            if t%80<55:
                za=ca(80+60*math.sin(t*0.07+phase))
                zs=F13.render("zz",True,MIDGRAY); zs.set_alpha(za)
                screen.blit(zs,(x+14,y-18))
        else:
            # Arms down, looking at paper
            pygame.draw.line(screen,skin,(x-12,y+bob+6),(x-14,y+22),5)
            pygame.draw.line(screen,skin,(x+12,y+bob+6),(x+14,y+22),5)
            # Head up, eyes open
            hcx=x; hcy=int(y+bob-8)
            pygame.draw.circle(screen,_shade(skin,-12),(hcx,hcy),13)
            pygame.draw.circle(screen,skin,(hcx-1,hcy-1),12)
            pygame.draw.ellipse(screen,(28,16,10),(hcx-13,hcy-14,26,11))
            # eyes: small dark circles
            pygame.draw.circle(screen,(40,25,15),(hcx-5,hcy-1),3)
            pygame.draw.circle(screen,(40,25,15),(hcx+5,hcy-1),3)
            pygame.draw.circle(screen,(10,8,14),(hcx-5,hcy-1),1)
            pygame.draw.circle(screen,(10,8,14),(hcx+5,hcy-1),1)

        # Rank badge above head
        badge=pygame.Surface((42,16),pygame.SRCALPHA)
        badge_col=(15,12,20,min(alpha,200))
        pygame.draw.rect(badge,badge_col,(0,0,42,16),border_radius=3)
        rs=FM3.render(f"#{s['rank']}",True,(160,155,175))
        rs.set_alpha(min(alpha,180))
        badge.blit(rs,(21-rs.get_width()//2,2))
        screen.blit(badge,(x-21,y-32+bob))
        if alpha<255:
            # fade in mask
            mask=pygame.Surface((50,80),pygame.SRCALPHA)
            mask.fill((16,14,22,255-alpha))
            screen.blit(mask,(x-25,y-35))

    def update(self):
        t=self.t; self.t+=1

        if not self._ambient_started:
            ambient_start('fan', vol=0.12, channel=15)
            self._ambient_started=True

        # ── Background: industrial dark ───────────────────────────────
        screen.fill((14,12,20))

        # Ceiling pipes / ducts
        for px2 in range(0,W,80):
            pygame.draw.rect(screen,(28,24,34),(px2,0,12,55))
            pygame.draw.rect(screen,(38,34,44),(0,50,W,10))
            pygame.draw.circle(screen,(32,28,38),(px2+6,50),8)

        # Conveyor belt at bottom (animated)
        self.conveyor_offset=(self.conveyor_offset+0.8)%50
        belt_y=H-70
        pygame.draw.rect(screen,(32,28,38),(0,belt_y,W,14))
        pygame.draw.rect(screen,(42,38,48),(0,belt_y+14,W,6))
        for lx2 in range(int(-50+self.conveyor_offset),W+50,50):
            pygame.draw.line(screen,(50,46,56),(lx2,belt_y+2),(lx2+30,belt_y+2),2)
            pygame.draw.line(screen,(50,46,56),(lx2,belt_y+10),(lx2+30,belt_y+10),2)
        # conveyor arrows direction hint
        for ax2 in range(80,W-60,140):
            a_a=ca(60+40*math.sin(t*0.04+ax2*0.01))
            pts=[(ax2,belt_y+7),(ax2+18,belt_y+7),(ax2+18,belt_y+3),(ax2+28,belt_y+10),
                 (ax2+18,belt_y+17),(ax2+18,belt_y+13),(ax2,belt_y+13)]
            as2=pygame.Surface((35,20),pygame.SRCALPHA)
            pygame.draw.polygon(as2,(*SICKLY,a_a),[(p[0]-ax2,p[1]-belt_y+1) for p in pts])
            screen.blit(as2,(ax2,belt_y-1))

        # Fans
        self._fan.update(0.09); self._fan.draw(screen)
        self._fan2.update(0.11); self._fan2.draw(screen)

        # Harsh tube lights (one per column of students)
        for lx2 in [140,370,600,830,1060]:
            lt=TubeLight(lx2-35,58,70,5)
            lt.state=0.85+0.15*math.sin(t*0.03+lx2*0.01)
            lt.draw(screen)
            # light cone downward
            cone=pygame.Surface((80,160),pygame.SRCALPHA)
            ca_cone=ca(int(8*lt.state))
            pygame.draw.polygon(cone,(220,215,200,ca_cone),[(40,0),(0,160),(80,160)])
            screen.blit(cone,(lx2-40,60))

        # Spotlight sweeping slowly
        self._spotlight_x += math.sin(t*0.012)*1.5
        self._spotlight_x = clamp(self._spotlight_x,100,W-100)
        spot=pygame.Surface((W,H),pygame.SRCALPHA)
        pygame.draw.circle(spot,(255,240,180,18),(int(self._spotlight_x),H//2),280)
        screen.blit(spot,(0,0))

        # ── Students ─────────────────────────────────────────────────
        for i,s in enumerate(self.students):
            s['alpha']=min(s['alpha']+clamp((t-i*4)*14,0,255),255)
            self._draw_student_card(s,t)

        # ── Top banner ───────────────────────────────────────────────
        banner=pygame.Surface((W,34),pygame.SRCALPHA)
        pygame.draw.rect(banner,(16,12,24,235),(0,0,W,34))
        pygame.draw.line(banner,(*SICKLY,80),(0,33),(W,33),1)
        bs=F18.render("COACHING CENTRE  ·  EST. 1997  ·  1,40,000 STUDENTS ENROLLED  ·  YOUR FUTURE IS OUR BUSINESS",
                      True,(100,120,90))
        banner.blit(bs,(W//2-bs.get_width()//2,8))
        screen.blit(banner,(0,0))

        # ── AIR Rank leaderboard (right panel) ──────────────────────
        board_w=195; board_h=260
        board=pygame.Surface((board_w,board_h),pygame.SRCALPHA)
        pygame.draw.rect(board,(18,48,28,230),(0,0,board_w,board_h))
        pygame.draw.rect(board,(40,80,50,200),(0,0,board_w,board_h),2)
        bh2=F16.render("AIR RANK",True,(140,190,140)); board.blit(bh2,(board_w//2-bh2.get_width()//2,8))
        pygame.draw.line(board,(50,90,60),(10,26),(board_w-10,26),1)
        top_ranks=[
            ("1","Rahul S.",GOLD),
            ("2","Priya M.",(200,200,200)),
            ("3","Arjun K.",(180,150,100)),
            ("—","...   ...   ...",MIDGRAY),
            ("—","...   ...   ...",MIDGRAY),
            ("—","...   ...   ...",MIDGRAY),
            ("?","You?",RED_EX),
        ]
        for ri,(num,name,col2) in enumerate(top_ranks):
            ry2=32+ri*30
            ns=FM3.render(num,True,col2); board.blit(ns,(10,ry2))
            pygame.draw.line(board,(40,70,45),(28,ry2+8),(30,ry2+8),1)
            nm=FM3.render(name,True,col2); board.blit(nm,(38,ry2))
            if ri==6:  # "You?" row — pulsing red
                pulse_a=ca(int(120+80*math.sin(t*0.08)))
                hl=pygame.Surface((board_w-4,22),pygame.SRCALPHA)
                pygame.draw.rect(hl,(*RED_EX,pulse_a//4),(0,0,board_w-4,22),border_radius=2)
                board.blit(hl,(2,ry2-3))
        screen.blit(board,(W-board_w-12,40))

        # ── Bottom text (clearly spaced above conveyor) ───────────────
        if t>55:
            ca3=clamp((t-80)*5,0,200)
            # Dark pill background so text is readable
            pill=pygame.Surface((520,28),pygame.SRCALPHA)
            pygame.draw.rect(pill,(10,8,16,ca3//2),(0,0,520,28),border_radius=5)
            screen.blit(pill,(W//2-260,belt_y-95))
            txt(screen,"the system processes 1.4 million students.",F18,GRAY,W//2,belt_y-82,ca3)
        if t>80:
            ca4=clamp((t-110)*4,0,180)
            pill2=pygame.Surface((520,26),pygame.SRCALPHA)
            pygame.draw.rect(pill2,(10,8,16,ca4//2),(0,0,520,26),border_radius=5)
            screen.blit(pill2,(W//2-260,belt_y-62))
            txt(screen,"not all of them make it out the other end.",F16,MIDGRAY,W//2,belt_y-50,ca4)

        # Scrolling ticker tape
        if t>30:
            self._ticker_x-=2.2
            ticker_text="  ★  SEATS LIMITED  ·  RANK OR REPEAT  ·  NO RANK NO FUTURE  ·  YOUR COMPETITION IS SLEEPING — ARE YOU?  ·  TOPPERS ONLY  ·  HARDWORK BEATS TALENT (WE HOPE)  "
            tw=F13.render(ticker_text,True,(80,100,65))
            if self._ticker_x < -tw.get_width(): self._ticker_x=W
            tw.set_alpha(140)
            screen.blit(tw,(int(self._ticker_x),belt_y-24))
            # second copy for seamless loop
            screen.blit(tw,(int(self._ticker_x)+tw.get_width(),belt_y-24))

        # Stat overlay (timed to not overlap banner)
        draw_stat_overlay("~10,000 student suicides annually — many exam-related",
                          "NCRB Report 2022 · National Crime Records Bureau",
                          t, appear_t=90, duration=95)

        # Sickly green tint — "factory" feel
        color_grade(SICKLY, 20)

        film_grain(28); chromatic(2); scanlines(22); vignette(140); dust(); letterbox()
        if t>55: hint(t)
        if t>150: self.done=True

# ══════════════════════════════════════════════════════════════════════
# SCENE 5  —  3 AM
# ══════════════════════════════════════════════════════════════════════
class Scene3AM(Scene):
    def __init__(self):
        super().__init__()
        self.typed="what even is the point"
        self.typed_shown=0
        self._piano=False; self._heart=False
        self.stars=[(random.randint(0,W),random.randint(0,H//2),
                     random.uniform(0.3,1.5),random.uniform(0,math.tau)) for _ in range(300)]
        self._parallax_x=0.0
        self._ambient_started=False

    def _draw_desk_scene(self,t):
        pygame.draw.rect(screen,(38,28,20),(W//2-280,H//2+20,560,18),border_radius=3)
        pygame.draw.rect(screen,(28,18,10),(W//2-260,H//2+38,520,120))
        books=[(W//2-220,H//2+5,(80,50,100),"Physics"),(W//2-160,H//2+3,(50,80,60),"Chem"),
               (W//2-100,H//2+1,(100,60,50),"Maths")]
        for bx2,by2,bc,bl in books:
            pygame.draw.rect(screen,bc,(bx2,by2,55,22),border_radius=2)
            ls=F13.render(bl,True,(200,195,210))
            screen.blit(ls,(bx2+4,by2+4))
            pygame.draw.polygon(screen,(bc[0]-20,bc[1]-20,bc[2]-20),
                                [(bx2+40,by2),(bx2+55,by2),(bx2+55,by2+14)])

        # Laptop
        lx=W//2-70; ly=H//2-60; lw=200; lh=130
        pygame.draw.rect(screen,(20,25,35),(lx,ly,lw,lh),border_radius=4)
        pygame.draw.rect(screen,(30,40,55),(lx,ly,lw,lh),2,border_radius=4)
        glow_s=pygame.Surface((lw,lh),pygame.SRCALPHA)
        pygame.draw.rect(glow_s,(40,70,120,20),(0,0,lw,lh),border_radius=4)
        screen.blit(glow_s,(lx,ly))
        pygame.draw.rect(screen,(45,42,50),(lx-8,ly+lh,lw+16,10),border_radius=2)
        inner=pygame.Surface((lw-8,lh-8)); inner.fill((15,18,25))
        pygame.draw.rect(inner,(25,28,38),(0,0,lw-8,16))
        pygame.draw.rect(inner,(18,20,30),(40,3,lw-90,10),border_radius=2)
        us=FM3.render("reddit.com/r/Anxiety",True,(80,90,110)); inner.blit(us,(43,4))
        content_lines=["How do I stop feeling like I'm","running out of time...","","↑ 4.2k  💬 847 comments"]
        for cli,cl in enumerate(content_lines):
            col2=(100,110,130) if cli<3 else (80,90,100)
            cs2=FM3.render(cl,True,col2); inner.blit(cs2,(5,22+cli*14))
        screen.blit(inner,(lx+4,ly+4))
        key_glow=pygame.Surface((lw+16,10),pygame.SRCALPHA)
        pygame.draw.rect(key_glow,(40,80,180,30),(0,0,lw+16,10),border_radius=2)
        screen.blit(key_glow,(lx-8,ly+lh))

        # Chai mug
        mx=W//2+165; my=H//2-10
        pygame.draw.rect(screen,CHAI,(mx-18,my-8,36,32),border_radius=5)
        pygame.draw.rect(screen,(50,33,18),(mx-20,my+24,40,6),border_radius=3)
        pygame.draw.ellipse(screen,CHAI,(mx-18,my-14,36,12))
        pygame.draw.rect(screen,(170,110,40),(mx+18,my,8,16),border_radius=2)
        pygame.draw.ellipse(screen,CHAI2,(mx-15,my-12,30,8))
        for si in range(3):
            st=((t*0.8+si*20)%40)
            sa=ca(max(0,100-st*3)); sy2=my-14-st//2
            sx2=mx-6+si*6+int(math.sin(st*0.3+si)*3)
            ss2=pygame.Surface((8,8),pygame.SRCALPHA)
            pygame.draw.circle(ss2,(*CHAI2,sa),(4,4),2)
            screen.blit(ss2,(sx2,sy2))

        # Student — rigged with slumped pose
        draw_student_rig(screen, W//2-140, H//2-15, pose='slumped', t=t,
                        skin=(160,125,90), shirt=(35,28,20))

    def update(self):
        t=self.t; self.t+=1

        if not self._ambient_started:
            ambient_start('fan', vol=0.08, channel=15)
            self._ambient_started=True

        # Parallax
        self._parallax_x += (math.sin(t*0.005)*8 - self._parallax_x)*0.02

        if not hasattr(self,'_bg'):
            bg=pygame.Surface((W,H)); ys=np.arange(H,dtype=np.float32)/H
            r=(15*(1-ys)+5*ys).astype(np.uint8)
            g=(12*(1-ys)+4*ys).astype(np.uint8)
            b=(40*(1-ys)+15*ys).astype(np.uint8)
            rgb=np.stack([r,g,b],axis=-1)
            rgb=np.broadcast_to(rgb[:,None,:],(H,W,3)).copy()
            pygame.surfarray.blit_array(bg,rgb.transpose(1,0,2))
            self._bg=bg
        screen.blit(self._bg,(0,0))

        # Stars (bg layer — drifts slower with parallax)
        px=int(self._parallax_x)
        for sx,sy2,ssz,ph in self.stars:
            a=ca(40+30*math.sin(t*0.018+ph))
            ss=pygame.Surface((int(ssz*2)+2,int(ssz*2)+2),pygame.SRCALPHA)
            pygame.draw.circle(ss,(220,215,240,a),(int(ssz)+1,int(ssz)+1),int(ssz)+1)
            screen.blit(ss,(int(sx)-int(ssz)-1+px//4,int(sy2)-int(ssz)-1))

        # Moon
        moon_glow=pygame.Surface((200,200),pygame.SRCALPHA)
        pygame.draw.circle(moon_glow,(180,185,210,12),(100,100),90)
        screen.blit(moon_glow,(120-100+px//3,60-100))
        pygame.draw.circle(screen,(210,210,230),(120+px//3,60),35)
        pygame.draw.circle(screen,(195,195,220),(120+px//3,60),33)
        for cx4,cy4,cr in [(110,52,5),(130,68,3),(118,72,4)]:
            pygame.draw.circle(screen,(185,185,205),(cx4+px//3,cy4),cr,1)

        # Laptop glow on ceiling
        laptop_glow=pygame.Surface((W,H),pygame.SRCALPHA)
        pygame.draw.ellipse(laptop_glow,(40,70,120,10),(W//2-100,H//2-150,200,120))
        screen.blit(laptop_glow,(0,0))

        # Window with city lights
        win_x=80+px//3; win_y=100; win_w=200; win_h=180
        pygame.draw.rect(screen,(8,12,20),(win_x,win_y,win_w,win_h))
        pygame.draw.rect(screen,(35,30,40),(win_x,win_y,win_w,win_h),3)
        for bi in range(60):
            bx3=win_x+5+((bi*37)%max(1,win_w-15))
            by3=win_y+5+((bi*23)%max(1,win_h-15))
            ba=random.randint(30,140)
            bc3=random.choice([(255,240,180),(255,160,80),(200,220,255),(255,200,100)])
            pygame.draw.rect(screen,(*bc3,ba),(bx3,by3,((bi*7)%4)+2,((bi*11)%5)+3))
        pygame.draw.line(screen,(35,30,40),(win_x+win_w//2,win_y),(win_x+win_w//2,win_y+win_h),2)
        pygame.draw.line(screen,(35,30,40),(win_x,win_y+win_h//2),(win_x+win_w,win_y+win_h//2),2)

        pygame.draw.rect(screen,(12,10,18),(0,H//2+20,W,H//2-20))
        self._draw_desk_scene(t)

        if t>15:
            ta=clamp((t-15)*5,0,220)
            txtr(screen,"3:47 AM",F56,GRAY,W-18,H-30,ta)

        if t>32:
            if not self._piano: sfx('piano_slow',0.4); self._piano=True
            self.typed_shown=min(self.typed_shown+0.22,len(self.typed))
            shown=self.typed[:int(self.typed_shown)]
            cursor="█" if int(t*0.05)%2==0 else " "
            ts=FM.render(f"> {shown}{cursor}",True,TEAL); ts.set_alpha(170)
            screen.blit(ts,(W//2-80,H//2-48))

        if t>58:
            ca5=clamp((t-90)*4,0,195)
            txt(screen,"the textbook is open.",F18,(90,85,100),W//2,H-80,ca5)
        if t>84:
            ca6=clamp((t-130)*4,0,180)
            txt(screen,"has been for 6 hours.",F18,(70,65,80),W//2,H-58,ca6)
        if t>100:
            ca7=clamp((t-155)*3,0,140)
            txt(screen,"nothing is going in.",F16,(55,52,65),W//2,H-38,ca7)

        thoughts=["kal exam hai aur mujhe kuch nahi aata","mummy ko kya bolenge agar rank nahi aayi",
                  "3 baj gaye. phir se.","kya sach mein IIT hi sab kuch hai?",
                  "neend aa rahi hai. no. study karo.","sharma uncle ka beta first aaya tha.",
                  "bas ek aur chapter. bas ek.","why does none of this feel real",
                  "kya main actually stupid hoon?","bas 4 ghante aur. ho jayega."]
        eng_thoughts=["[exam tomorrow and I know nothing]","[what will I tell mum if I don't rank]",
                       "[3am again]","[is IIT really everything?]","[sleepy. no. study.]",
                       "[Sharma uncle's son came first]","[just one more chapter. just one.]",
                       "[why does none of this feel real]","[am I actually stupid?]",
                       "[just 4 more hours. it'll be ok]"]
        ti=((t-60)//70)%len(thoughts) if t>60 else 0
        tphase=(t-60)%70 if t>60 else 0
        if t>60 and tphase<60:
            tfade=clamp(tphase*6,0,160) if tphase<15 else clamp((60-tphase)*5,0,160)
            trise=tphase*0.7
            thought_s=F16.render(f"「{thoughts[ti]}」",True,lc(MIDGRAY,TEAL,tphase/60))
            thought_s.set_alpha(ca(tfade))
            screen.blit(thought_s,(W//2-thought_s.get_width()//2, int(H//2-90-trise)))
            if ti < len(eng_thoughts):
                es=F13.render(eng_thoughts[ti],True,(55,65,75))
                es.set_alpha(ca(tfade*0.5))
                screen.blit(es,(W//2-es.get_width()//2, int(H//2-68-trise)))

        if t==70 and not self._heart: sfx('heart',0.4); self._heart=True

        if t>39:
            dread=clamp((t-60)*0.5,0,35)
            dramatic_overlay((5,10,30),dread)

        # Color grade: deep blue shift for 3am
        color_grade((0, 5, 35), 30)

        film_grain(34); chromatic(3); scanlines(24); vignette(150); dust(); flicker(t,0.008,8); letterbox()
        if t>58: hint(t)

# ══════════════════════════════════════════════════════════════════════
# SCENE 6  —  EXAM DAY  (interactive bubble sheet!)
# ══════════════════════════════════════════════════════════════════════
class SceneExam(Scene):
    def __init__(self):
        super().__init__()
        self.hands=[]
        for i in range(15):
            col_n2=i%5; row=i//5
            x=140+col_n2*230; y=140+row*150
            phase=random.uniform(0,math.tau)
            speed=random.uniform(0.8,1.4)
            skin=random.choice([(220,180,140),(200,160,120),(185,145,110)])
            self.hands.append((x,y,phase,speed,skin))
        self._pen_sfx=set(); self._heart2=False
        self.panic_t=0
        self._tube_lights=[TubeLight(100+i*240, 0, 80, 6) for i in range(5)]
        self._ambient_started=False

        # Interactive bubble sheet state
        self.interactive=False
        self.bubble_answers={}  # question_idx -> chosen option (a/b/c/d)
        self.bubble_questions=[
            ("If f(x) = x² - 3x + 2, find f(f(0))", "A) 0", "B) 2", "C) 6", "D) -2"),
            ("Hybridization of central atom in PCl₅", "A) sp²", "B) sp³", "C) sp³d", "D) sp²d"),
            ("Battle of Plassey was fought in:", "A) 1757", "B) 1764", "C) 1849", "D) 1857"),
        ]
        self.selected_q=0; self.selected_opt=None
        self.submitted=False; self.result_shown=False
        self.interactive_t=0

    def handle(self, ev):
        if self.interactive and not self.submitted:
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_a, pygame.K_b, pygame.K_c, pygame.K_d):
                    opt = {pygame.K_a:0,pygame.K_b:1,pygame.K_c:2,pygame.K_d:3}[ev.key]
                    self.bubble_answers[self.selected_q]=opt
                    sfx('pen',0.4)
                    if len(self.bubble_answers)>=len(self.bubble_questions):
                        pass  # let them hit Enter
                if ev.key in (pygame.K_1,pygame.K_2,pygame.K_3):
                    self.selected_q={pygame.K_1:0,pygame.K_2:1,pygame.K_3:2}[ev.key]
                if ev.key == pygame.K_RETURN and len(self.bubble_answers)>=1:
                    self.submitted=True; self.interactive_t=self.t
                    sfx('smash',0.4)
        else:
            super().handle(ev)

    def _draw_interactive_sheet(self):
        t=self.t
        sheet_x=W//2-260; sheet_y=H//2-180; sw=520; sh=380
        sheet=pygame.Surface((sw,sh),pygame.SRCALPHA)
        pygame.draw.rect(sheet,(248,244,238,240),(0,0,sw,sh),border_radius=4)
        pygame.draw.rect(sheet,(180,175,165,200),(0,0,sw,sh),2,border_radius=4)

        # Header
        pygame.draw.rect(sheet,(BLUE_I[0],BLUE_I[1],BLUE_I[2],200),(0,0,sw,28))
        hs=FM2.render("JEE MAINS 2026 — OMR ANSWER SHEET (attempt 1 of 2)",True,WHITE)
        sheet.blit(hs,(sw//2-hs.get_width()//2,5))
        pygame.draw.line(sheet,(180,175,165),(10,35),(sw-10,35),1)

        # Instruction
        instr=F13.render("Press 1/2/3 to select question · Press A/B/C/D to fill · ENTER to submit",True,(80,75,90))
        sheet.blit(instr,(sw//2-instr.get_width()//2,42))

        y_off=65
        for qi,qdata in enumerate(self.bubble_questions):
            question=qdata[0]; opts=qdata[1:]
            qcol = (40,35,45) if qi!=self.selected_q else BLUE_I
            qsel_bg=pygame.Surface((sw-16,14),pygame.SRCALPHA)
            if qi==self.selected_q:
                pygame.draw.rect(qsel_bg,(0,56,168,30),(0,0,sw-16,14),border_radius=2)
                sheet.blit(qsel_bg,(8,y_off-2))
            qs=F13.render(f"Q{qi+1}. {question}",True,qcol); sheet.blit(qs,(12,y_off))
            y_off+=18
            for oi,(opt) in enumerate(opts):
                bx=20+oi*120; by=y_off
                # Bubble
                filled=self.bubble_answers.get(qi)==oi
                pygame.draw.circle(sheet,(80,75,90),(bx+6,by+5),6,1)
                if filled:
                    pygame.draw.circle(sheet,(30,25,40),(bx+6,by+5),4)
                os=F13.render(opt,True,(50,45,55) if not filled else BLUE_I)
                sheet.blit(os,(bx+14,by-1))
            y_off+=22

        # Submit hint
        if not self.submitted:
            subh=F13.render("[ ENTER to submit ]",True,(100,95,110) if len(self.bubble_answers)>=1 else (55,50,60))
            sheet.blit(subh,(sw//2-subh.get_width()//2,sh-22))

        # Result
        if self.submitted:
            dt=t-self.interactive_t
            correct_answers=[1,2,0]  # B, C, A
            all_wrong = all(self.bubble_answers.get(i)!=correct_answers[i]
                           for i in range(len(self.bubble_questions)))
            ra=ca(clamp((dt-10)*12,0,240))
            if dt>10:
                res_col = RED_EX if all_wrong else TEAL
                score_count=sum(1 for i in range(len(self.bubble_questions))
                               if self.bubble_answers.get(i)==correct_answers[i])
                result_s=F22.render(f"SCORE: {score_count}/{len(self.bubble_questions)}",True,res_col)
                result_s.set_alpha(ra)
                sheet.blit(result_s,(sw//2-result_s.get_width()//2,sh-50))
                if all_wrong or score_count==0:
                    msg=F16.render("this is how it feels.",True,RED_EX); msg.set_alpha(ra)
                    sheet.blit(msg,(sw//2-msg.get_width()//2,sh-28))
                    if dt>20 and not self._heart2:
                        sfx('heart_fast',0.7); self._heart2=True

        screen.blit(sheet,(sheet_x,sheet_y))

        # Instructions
        if not self.interactive:
            inst=F16.render("[ SPACE to fill in your own answers ]",True,MIDGRAY)
            inst.set_alpha(120)
            screen.blit(inst,(W//2-inst.get_width()//2, sheet_y+sh+8))

    def update(self):
        t=self.t; self.t+=1

        if not self._ambient_started:
            ambient_start('breath', vol=0.15, channel=16)
            self._ambient_started=True

        screen.fill((20,18,26))

        # Tube lights
        for tl in self._tube_lights: tl.update(t); tl.draw(screen)

        # Students
        for i,(x,y,phase,speed,skin) in enumerate(self.hands):
            a=clamp((t-i*4)*15,0,255)
            if a<5: continue
            sheet=pygame.Surface((170,110),pygame.SRCALPHA)
            pygame.draw.rect(sheet,(248,244,238,min(a,225)),(0,0,170,110),border_radius=2)
            pygame.draw.rect(sheet,(180,175,165,min(a,180)),(0,0,170,110),1,border_radius=2)
            for li in range(7):
                llen=((i*7+li)*37)%100+55
                pygame.draw.line(sheet,(120,115,125,min(a,160)),(8,16+li*13),(8+llen,16+li*13),1)
            pygame.draw.line(sheet,(220,150,150,min(a,150)),(28,0),(28,110),1)
            pygame.draw.line(sheet,(180,200,220,min(a,120)),(0,28),(170,28),1)
            screen.blit(sheet,(x-85,y-55))
            bob=int(2*math.sin(t*0.04+phase))
            draw_student_rig(screen, x, y-60+bob, pose='writing', t=t, skin=skin,
                           shirt=(45,35,55))

        # Invigilator
        inv_x=((t*1.2)%(W+100))-50
        draw_student_rig(screen, int(inv_x), H-100, pose='neutral', t=t,
                        skin=(150,120,90), shirt=(30,25,35))

        # Clock
        ck_x=W-60; ck_y=50
        pygame.draw.circle(screen,(50,45,55),(ck_x,ck_y),28)
        pygame.draw.circle(screen,(190,185,195),(ck_x,ck_y),24)
        hour_p=(t%360)/360; min_p=(t%60)/60
        hour_a=-math.pi/2+hour_p*math.tau; min_a=-math.pi/2+min_p*math.tau
        pygame.draw.line(screen,(40,35,45),(ck_x,ck_y),(ck_x+int(14*math.cos(hour_a)),ck_y+int(14*math.sin(hour_a))),3)
        pygame.draw.line(screen,(40,35,45),(ck_x,ck_y),(ck_x+int(20*math.cos(min_a)),ck_y+int(20*math.sin(min_a))),2)
        pygame.draw.circle(screen,(60,55,65),(ck_x,ck_y),3)
        if t%30==0: sfx('pen',0.3)

        # Show interactive sheet when scene is calm enough
        if t > 30:
            self._draw_interactive_sheet()
            if not self.interactive and t>35:
                # Enable interaction after a moment
                self.interactive=True

        # Status bar
        status=pygame.Surface((W,28),pygame.SRCALPHA)
        status.fill((15,12,20,210))
        screen.blit(status,(0,H-28))
        time_left=max(0,180-t//2)
        ts2=FM2.render(f"TIME REMAINING: {time_left//60:02d}:{time_left%60:02d}  |  DO NOT LOOK UP  |  MOBILE PHONES NOT ALLOWED  |  BOARD 2026",True,(100,95,115))
        scroll_x=W-(t*1.5%W*2)
        screen.blit(ts2,(int(scroll_x),H-24))

        # Panic
        if t==100:
            sfx('heart_fast',0.7); self.panic_t=t
        if self.panic_t and t-self.panic_t<60:
            dt=t-self.panic_t
            pa=200*math.exp(-dt*0.06)
            dramatic_overlay((120,0,0),ca(pa*0.5))
            shake=int(4*math.exp(-dt*0.08)*math.sin(dt*0.8))
            txt(screen,"...blank.",F56,RED_EX,W//2+shake,H//2+20,ca(pa))
            if dt>25: txt(screen,"nothing.",F28,(160,30,30),W//2-shake,H//2+68,ca(pa*0.6))

        red_creep=clamp(t*0.3,0,22)
        dramatic_overlay((40,0,0),red_creep)

        if t>19:
            exam_thoughts=["formula bhool gaya","2 ghante mein 3 questions","neend aa rahi hai",
                          "haath kaamp raha hai","mummy wait kar rahi hongi",
                          "please koi hint do","kal raat kyu soye","sab ko pata hai, sirf mujhe nahi",
                          "ruk. soch. soch.","likh. kuch bhi likh."]
            eng_exam=["[forgot the formula]","[2 hours for 3 questions]","[so sleepy]",
                     "[hand is shaking]","[mum is waiting]","[please someone give a hint]",
                     "[why didn't I sleep last night]","[everyone knows, just not me]",
                     "[stop. think. think.]","[write. just write something.]"]
            eti=(t//55)%len(exam_thoughts); ephase=t%55
            if 5<ephase<50:
                efa=clamp(ephase*8,0,100) if ephase<12 else clamp((50-ephase)*5,0,100)
                es=F13.render(f"[ {exam_thoughts[eti]} ]",True,lc((80,70,90),(150,100,100),ephase/50))
                es.set_alpha(ca(efa))
                screen.blit(es,(W//2-es.get_width()//2,H-52))
                if eti<len(eng_exam):
                    ee=F13.render(eng_exam[eti],True,(50,45,58)); ee.set_alpha(ca(efa*0.6))
                    screen.blit(ee,(W//2-ee.get_width()//2,H-36))

        film_grain(24); chromatic(2); scanlines(22); vignette(140); dust(); letterbox()
        if t>65 and not self.interactive: hint(t)

# ══════════════════════════════════════════════════════════════════════
# SCENE 7  —  RESULT DAY
# ══════════════════════════════════════════════════════════════════════
class SceneResult(Scene):
    def __init__(self):
        super().__init__()
        self._server_down=True
        self._retries=0; self._retry_t=0
        self._revealed=False; self._reveal_t=0
        self._call=False; self._call_t=0
        self.loading_dots=0
        self._heart_seq=[0,0,0]; self._heart_t=0
        self._score_sfx=False

    def _draw_reactive_heartbeat(self, t):
        """Heartbeat that speeds up when grade appears"""
        if t < 120: return
        local_t = t - 120
        # Accelerating rate
        rate = 1.0 + clamp(local_t*0.02, 0, 1.5)
        beat_period = int(60/rate)
        if local_t % beat_period == 0:
            sfx('heart_fast' if rate>1.5 else 'heart', 0.3+rate*0.1)
        # Visual pulse
        pulse_phase = (local_t % beat_period) / beat_period
        if pulse_phase < 0.2:
            pa = ca(int(clamp(pulse_phase/0.2,0,1)*60))
            dramatic_overlay((60,0,0), pa)

    def update(self):
        t=self.t; self.t+=1
        screen.fill((10,8,15))
        warm=pygame.Surface((W,H),pygame.SRCALPHA)
        pygame.draw.circle(warm,(255,220,150,8),(W//2,0),500)
        screen.blit(warm,(0,0))

        phone_x=W//2-100; phone_y=60; phone_w=200; phone_h=400
        pygame.draw.rect(screen,(15,15,20),(phone_x,phone_y,phone_w,phone_h),border_radius=16)
        pygame.draw.rect(screen,(35,32,40),(phone_x,phone_y,phone_w,phone_h),2,border_radius=16)
        screen_rect=pygame.Rect(phone_x+6,phone_y+20,phone_w-12,phone_h-40)
        pygame.draw.rect(screen,(8,10,16),screen_rect,border_radius=8)
        pygame.draw.rect(screen,(18,18,24),(phone_x+6,phone_y+20,phone_w-12,18),border_radius=8)
        sf2=FM3.render("9:47 AM    ▌▌▌   WiFi  88%",True,(140,135,150))
        screen.blit(sf2,(phone_x+12,phone_y+23))

        browser_y=phone_y+42
        pygame.draw.rect(screen,(20,22,30),(phone_x+8,browser_y,phone_w-16,22))
        url_s=FM3.render("cbse.gov.in/results",True,(80,130,200))
        screen.blit(url_s,(phone_x+14,browser_y+5))

        content_y=browser_y+30

        if t<60:
            dots=("."*((t//15)%4))
            ls=F18.render(f"Loading{dots}",True,(100,100,120))
            screen.blit(ls,(phone_x+phone_w//2-ls.get_width()//2,content_y+60))
            prog=clamp(t/60,0,0.9)
            pygame.draw.rect(screen,(30,28,38),(phone_x+20,content_y+90,phone_w-40,8),border_radius=4)
            pygame.draw.rect(screen,(60,100,180),(phone_x+20,content_y+90,int((phone_w-40)*prog),8),border_radius=4)
        elif t<90:
            if not self._revealed:
                ed=pygame.Surface((phone_w-16,phone_h-80),pygame.SRCALPHA)
                pygame.draw.rect(ed,(15,12,20,220),(0,0,phone_w-16,phone_h-80))
                e1=F14.render("SERVER ERROR",True,RED_EX)
                e2=FM3.render("cbse.gov.in is DOWN",True,(150,120,120))
                e3=FM3.render("for everyone.",True,(120,100,100))
                e4=FM3.render(f"Retrying... ({(t-60)//5+1})",True,(80,90,110))
                ed.blit(e1,((phone_w-16)//2-e1.get_width()//2,30))
                ed.blit(e2,((phone_w-16)//2-e2.get_width()//2,65))
                ed.blit(e3,((phone_w-16)//2-e3.get_width()//2,82))
                ed.blit(e4,((phone_w-16)//2-e4.get_width()//2,130))
                screen.blit(ed,(phone_x+8,content_y))
        elif t<150:
            self._revealed=True
            result_a=ca(clamp((t-90)*8,0,255))
            pygame.draw.rect(screen,(BLUE_I[0],BLUE_I[1],BLUE_I[2],result_a),(phone_x+8,content_y,phone_w-16,28))
            hs3=FM3.render("CBSE CLASS XII RESULT 2026",True,WHITE); hs3.set_alpha(result_a)
            screen.blit(hs3,(phone_x+phone_w//2-hs3.get_width()//2,content_y+7))
            name_a=ca(clamp((t-105)*10,0,240))
            ns=F16.render("ROLL NO: 1234567",True,CREAM); ns.set_alpha(name_a)
            screen.blit(ns,(phone_x+14,content_y+35))
            score_a=ca(clamp((t-120)*12,0,255))
            if score_a>10:
                if not self._score_sfx and score_a>50:
                    sfx('cash',0.5); self._score_sfx=True
                score_s=F36.render("94.6%",True,GOLD); score_s.set_alpha(score_a)
                screen.blit(score_s,(phone_x+phone_w//2-score_s.get_width()//2,content_y+65))
                rank_s=FM3.render("DISTRICT RANK: 12",True,TEAL); rank_s.set_alpha(ca(clamp((t-135)*8,0,220)))
                screen.blit(rank_s,(phone_x+phone_w//2-rank_s.get_width()//2,content_y+105))
        else:
            pygame.draw.rect(screen,(BLUE_I[0],BLUE_I[1],BLUE_I[2]),(phone_x+8,content_y,phone_w-16,28))
            hs4=FM3.render("CBSE CLASS XII RESULT 2026",True,WHITE)
            screen.blit(hs4,(phone_x+phone_w//2-hs4.get_width()//2,content_y+7))
            score_s2=F36.render("94.6%",True,GOLD)
            screen.blit(score_s2,(phone_x+phone_w//2-score_s2.get_width()//2,content_y+65))
            if t>100:
                call_a=ca(clamp((t-155)*10,0,230))
                call_bg=pygame.Surface((phone_w-12,120),pygame.SRCALPHA)
                pygame.draw.rect(call_bg,(25,22,32,220),(0,0,phone_w-12,120),border_radius=8)
                caller=F16.render("Maa  📞",True,GREEN_I); caller.set_alpha(call_a)
                call_bg.blit(caller,(phone_w//2-20-caller.get_width()//2,18))
                sub2=FM3.render("Incoming call...",True,(100,120,100)); sub2.set_alpha(ca(clamp(call_a,0,180)))
                call_bg.blit(sub2,(phone_w//2-20-sub2.get_width()//2,44))
                pygame.draw.circle(call_bg,(30,160,60),(phone_w//4-12,90),18)
                screen.blit(call_bg,(phone_x+8,phone_y+260))

        # Reactive heartbeat
        self._draw_reactive_heartbeat(t)

        for hand_side in [-1,1]:
            hbx=phone_x+(phone_w if hand_side==1 else 0)
            pygame.draw.ellipse(screen,(200,165,130),
                (hbx+hand_side*(-5 if hand_side==1 else -5),phone_y+phone_h-100,20,80))
            for fi in range(4):
                fx=hbx+hand_side*(-3+fi*2 if hand_side==1 else 2-fi*2)
                pygame.draw.ellipse(screen,(195,160,125),(fx+hand_side*2,phone_y+phone_h-105+fi*4,8,20))

        sx2=W-120; sy2=H//2
        draw_student_rig(screen, sx2, sy2-10, pose='tense', t=t)

        if t>104:
            ca7=clamp((t-160)*5,0,190)
            txt(screen,"the server was down for 18 hours.",F16,GRAY,W//2+120,H-58,ca7)
        if t>123:
            ca8=clamp((t-190)*4,0,170)
            txt(screen,"the parents were up for 24.",F16,MIDGRAY,W//2+120,H-36,ca8)

        film_grain(26); chromatic(2); scanlines(22); vignette(135); dust(); letterbox()
        if t>71: hint(t)

# ══════════════════════════════════════════════════════════════════════
# SCENE 8  —  THE PHONE CALL
# ══════════════════════════════════════════════════════════════════════
class SceneCall(Scene):
    def __init__(self):
        super().__init__()
        self.lines=[
            ("94.6 aaya maa...",       CREAM,   45, True),
            ("",                        CREAM,   75, False),
            ("Arre...",                 CHAI2,   80, False),
            ("",                        CREAM,  100, False),
            ("Bahut accha kiya beta.",  CHAI2,  110, False),
            ("",                        CREAM,  140, False),
            ("Bahut accha kiya.",       CHAI2,  150, False),
            ("",                        CREAM,  185, False),
            ("(that was enough.)",      GRAY,   200, None),
        ]
        self._heart3=False; self._piano2=False
        self.alphas=[0]*len(self.lines)

    def update(self):
        t=self.t; self.t+=1
        screen.fill(BLACK)
        film_grain(10)
        if t==20 and not self._piano2: sfx('piano_slow',0.5); self._piano2=True
        if t==50 and not self._heart3: sfx('heart',0.5); self._heart3=True

        phone_glow=pygame.Surface((W,H),pygame.SRCALPHA)
        pygame.draw.ellipse(phone_glow,(50,100,180,ca(clamp(t*3,0,20))),(W//2-200,H//2-150,400,300))
        screen.blit(phone_glow,(0,0))

        # Call UI
        if t>10:
            a0=clamp((t-10)*5,0,150)
            txt(screen,"📞  Maa",F36,CHAI2,W//2,H//2-160,a0)
            pygame.draw.line(screen,(*CHAI,ca(a0)),(W//2-60,H//2-135),(W//2+60,H//2-135),1)

        ly=H//2-100
        for i,(line,col,delay,is_student) in enumerate(self.lines):
            if t>delay: self.alphas[i]=min(self.alphas[i]+7,200 if line else 0)
            if self.alphas[i]>0 and line:
                a=self.alphas[i]
                if is_student:
                    bubble=pygame.Surface((280,38),pygame.SRCALPHA)
                    pygame.draw.rect(bubble,(40,70,120,ca(a)),(0,0,280,38),border_radius=8)
                    bs2=F22.render(line,True,CREAM); bs2.set_alpha(ca(a))
                    bubble.blit(bs2,(140-bs2.get_width()//2,8))
                    screen.blit(bubble,(W//2+50,ly+i*40))
                elif is_student is False and line:
                    bubble=pygame.Surface((300,38),pygame.SRCALPHA)
                    pygame.draw.rect(bubble,(50,38,22,ca(a)),(0,0,300,38),border_radius=8)
                    bs3=F22.render(line,True,CHAI2); bs3.set_alpha(ca(a))
                    bubble.blit(bs3,(150-bs3.get_width()//2,8))
                    screen.blit(bubble,(W//2-350,ly+i*40))
                else:
                    txt(screen,line,F18,GRAY,W//2,ly+i*40,a)

        # English caption for key Hindi lines
        if t>45:
            ha=clamp((t-45)*8,0,150)
            txt(screen,"[Maa, I got 94.6]",F13,(60,55,68),W//2+190,ly+0*40+22,ha)
        if t>110:
            ha2=clamp((t-110)*8,0,140)
            txt(screen,"[You did very well, child.]",F13,(55,45,30),W//2-350+150,ly+4*40+22,ha2)

        if t>149:
            ea=clamp((t-230)*3,0,180)
            txt(screen,"she cried after hanging up.",F18,MIDGRAY,W//2,H-55,ea)
        if t>172:
            ea2=clamp((t-265)*3,0,160)
            txt(screen,"you did too.",F18,GRAY,W//2,H-32,ea2)

        # Color grade: warm amber (the call)
        color_grade((25, 12, 0), 15)

        scanlines(18); chromatic(1); vignette(155); film_grain(22); dust(); letterbox()
        if t>182: hint(t)

# ══════════════════════════════════════════════════════════════════════
# SCENE IX  (new)  —  THE FRIEND
# A small moment of connection before the edge
# ══════════════════════════════════════════════════════════════════════
class SceneFriend(Scene):
    def __init__(self):
        super().__init__()
        self._tiffin=False; self._piano=False
        self._parallax_x=0.0
        self.slide_x=W+100  # tiffin slides from right

    def update(self):
        t=self.t; self.t+=1

        # Parallax
        self._parallax_x += (math.sin(t*0.006)*10 - self._parallax_x)*0.025

        # Classroom scene, two students at desks, late afternoon warm light
        screen.fill((16,14,20))
        # Warm evening light from window
        warm=pygame.Surface((W,H),pygame.SRCALPHA)
        pygame.draw.ellipse(warm,(255,180,80,18),(W-300,-50,500,400))
        screen.blit(warm,(0,0))

        # Two desks
        desk1_x=W//2-180; desk2_x=W//2+80
        for dx in [desk1_x, desk2_x]:
            pygame.draw.rect(screen,(55,42,28),(dx-80,H//2+40,160,16),border_radius=3)
            pygame.draw.rect(screen,(40,30,18),(dx-70,H//2+56,140,90))

        # Student 1 — our protagonist, hunched, exhausted
        draw_student_rig(screen, desk1_x, H//2-20, pose='slumped', t=t,
                        skin=(215,175,135), shirt=(50,40,70))

        # Student 2 — the friend, looking sideways
        draw_student_rig(screen, desk2_x, H//2-20, pose='neutral', t=t,
                        skin=(200,160,120), shirt=(40,65,50))

        # The tiffin slides across
        if t > 30:
            slide_target = desk1_x + 20
            self.slide_x += (slide_target - self.slide_x) * 0.08
            tx2=int(self.slide_x); ty2=H//2+35
            # Tiffin box
            pygame.draw.rect(screen,(160,130,80),(tx2-20,ty2,40,28),border_radius=4)
            pygame.draw.rect(screen,(180,150,90),(tx2-20,ty2,40,28),1,border_radius=4)
            pygame.draw.rect(screen,(140,110,60),(tx2-16,ty2+4,32,6),border_radius=2)
            pygame.draw.line(screen,(200,170,100),(tx2,ty2),(tx2,ty2-6),2)

            if t==31 and not self._tiffin: sfx('tiffin',0.6); self._tiffin=True

        # No words spoken. Just this.
        if t>50:
            a=clamp((t-70)*4,0,160)
            txt(screen,"no words.",F22,GRAY,W//2,H-70,a)
        if t>80:
            a2=clamp((t-110)*4,0,140)
            txt(screen,"just a tiffin, slid across a desk.",F18,MIDGRAY,W//2,H-45,a2)
        if t>110:
            a3=clamp((t-150)*4,0,120)
            txt_bilingual(screen,"yaar, kha le.","[hey, eat something.]",
                         F18,F13,CHAI2,(65,50,30),W//2,H-36,a3)

        if t>40 and not self._piano: sfx('piano',0.35); self._piano=True

        # Stat
        draw_stat_overlay("Social support cuts adolescent depression risk by 40%",
                          "NCERT Mental Health Survey 2022",
                          t, appear_t=60, duration=80)

        # Color grade: warm amber — this is the light scene
        color_grade((30, 12, 0), 18)

        film_grain(24); chromatic(2); scanlines(20); vignette(130); dust(); letterbox()
        if t>45: hint(t)
        if t>160: self.done=True

# ══════════════════════════════════════════════════════════════════════
# SCENE X  —  THE EDGE
# ══════════════════════════════════════════════════════════════════════
class SceneEdge(Scene):
    def __init__(self):
        super().__init__()
        self._piano=False; self._heart=False; self._type=False
        self.search_text="how to make the pain sto"
        self.search_shown=0.0
        self.unsent=[
            ("mummy, mujhe maaf kar dena.",   CHAI2),
            ("main bahut thak gaya hoon.",     CREAM),
            ("I just want it to stop.",        GRAY),
            ("I tried. I really tried.",       MIDGRAY),
        ]
        self.unsent_alpha=[0]*len(self.unsent)
        self.words=[
            ("RANK",       W//2-280, H//4,    RED_EX,   F56),
            ("IIT",        W//2+160, H//4+20, RED_EX,   F48),
            ("95%",        W//2-180, H//3+10, ORANGE,   F36),
            ("TOPPER",     W//2+100, H//3-10, ORANGE,   F36),
            ("SHARMA JI",  W//2-260, H//2-40, MIDGRAY,  F28),
            ("FUTURE",     W//2+180, H//2-20, MIDGRAY,  F28),
            ("DISAPPOINT", W//2-200, H//2+40, DIM_RED,  F22),
            ("FAILURE",    W//2+120, H//2+60, DIM_RED,  F22),
        ]
        self.word_alpha=[0]*len(self.words)
        self.word_y_off=[0.0]*len(self.words)
        self._stars=[(random.randint(0,W), random.randint(0,H//3),
                      random.uniform(0.4,1.2)) for _ in range(120)]
        self._candle_flicker=0.0

    def _draw_student_silhouette(self, t):
        sx=W//2; sy=H//2+80
        pygame.draw.rect(screen,(8,7,12),(sx-120,sy-200,240,220))
        pygame.draw.rect(screen,(12,10,16),(sx-200,sy+60,400,80))
        # Rigged: seated on floor, collapsed posture
        draw_student_rig(screen, sx, sy-30, pose='seated_floor', t=t,
                        skin=(175,138,102), shirt=(22,18,14))
        # Phone on floor
        phone_ang=0.3; px=sx+52; py=sy+28
        phone_surf=pygame.Surface((28,48),pygame.SRCALPHA)
        pygame.draw.rect(phone_surf,(15,15,20,220),(0,0,28,48),border_radius=4)
        pygame.draw.rect(phone_surf,(8,8,10,180),(3,4,22,38),border_radius=2)
        rotated=pygame.transform.rotate(phone_surf,20)
        screen.blit(rotated,(px-rotated.get_width()//2,py-rotated.get_height()//2))
        if t>40:
            glow_a=ca(clamp((t-40)*2,0,18)+int(8*math.sin(t*0.04)))
            glow=pygame.Surface((80,40),pygame.SRCALPHA)
            pygame.draw.ellipse(glow,(40,60,120,glow_a),(0,0,80,40))
            screen.blit(glow,(px-40,py+20))

    def _draw_phone_screen(self, t):
        if t < 60: return
        fade_in=clamp((t-60)*6,0,240)
        px=W//2-220; py=H//2-80; pw=200; ph=300
        phone=pygame.Surface((pw,ph),pygame.SRCALPHA)
        pygame.draw.rect(phone,(12,12,18,ca(fade_in)),(0,0,pw,ph),border_radius=10)
        pygame.draw.rect(phone,(30,28,38,ca(fade_in//2)),(0,0,pw,ph),2,border_radius=10)
        pygame.draw.rect(phone,(20,22,30,ca(fade_in)),(8,24,pw-16,18),border_radius=3)
        url=FM3.render("google.com",True,(60,80,140)); url.set_alpha(ca(fade_in//2))
        phone.blit(url,(12,28))
        pygame.draw.rect(phone,(22,24,32,ca(fade_in)),(8,52,pw-16,28),border_radius=4)
        pygame.draw.rect(phone,(45,42,58,ca(fade_in//2)),(8,52,pw-16,28),1,border_radius=4)
        if t>80:
            self.search_shown=min(self.search_shown+0.15, len(self.search_text))
            shown=self.search_text[:int(self.search_shown)]
            cursor="█" if int(t*0.06)%2==0 else " "
            ts=FM3.render(shown+cursor, True, (200,195,210))
            ts_a=min(ca(clamp((t-80)*8,0,230)), ca(fade_in))
            ts.set_alpha(ts_a)
            phone.blit(ts,(12,59))
        if t>160 and int(self.search_shown)>=len(self.search_text):
            del_prog=clamp((t-160)*0.08,0,len(self.search_text))
            remaining=self.search_text[:max(0,len(self.search_text)-int(del_prog))]
            ts2=FM3.render(remaining+"_",True,(140,130,150))
            ts2.set_alpha(ca(clamp((t-160)*4,0,200)))
            phone.blit(ts2,(12,59))
        screen.blit(phone,(px,py))

    def update(self):
        t=self.t; self.t+=1
        screen.fill((2,2,5))

        for sx2,sy2,ssz in self._stars:
            star_a=ca(max(0, 60 - t*0.15 + 20*math.sin(t*0.02+sx2*0.01)))
            if star_a>3:
                ss=pygame.Surface((int(ssz*2)+2,int(ssz*2)+2),pygame.SRCALPHA)
                pygame.draw.circle(ss,(200,195,220,star_a),(int(ssz)+1,int(ssz)+1),int(ssz))
                screen.blit(ss,(int(sx2)-int(ssz),int(sy2)-int(ssz)))

        # Candle
        cx=W-90; cy=H//2+20
        self._candle_flicker=self._candle_flicker*0.85+random.uniform(-1,1)*0.15
        flk=self._candle_flicker
        pygame.draw.rect(screen,(200,180,130),(cx-5,cy,10,60),border_radius=2)
        pygame.draw.rect(screen,(170,150,110),(cx-4,cy+2,8,58),border_radius=2)
        pygame.draw.ellipse(screen,(195,175,125),(cx-7,cy+55,14,12))
        pygame.draw.line(screen,(50,40,30),(cx,cy),(cx+int(flk*2),cy-8),1)
        if t%4!=0:
            fa2=ca(clamp(t*4,0,200)+int(flk*20))
            flame_col=lc((255,200,60),(255,120,20),0.5+flk*0.3)
            fl=pygame.Surface((20,30),pygame.SRCALPHA)
            pygame.draw.ellipse(fl,(*flame_col,fa2),(3,8,14,20))
            pygame.draw.ellipse(fl,(255,240,180,ca(fa2*0.6)),(6,12,8,12))
            screen.blit(fl,(cx-10+int(flk*3),cy-28))
            cg=pygame.Surface((120,120),pygame.SRCALPHA)
            pygame.draw.circle(cg,(*flame_col,ca(12+int(flk*5))),(60,60),55)
            screen.blit(cg,(cx-60,cy-60))

        for i,(word,wx,wy,col,font) in enumerate(self.words):
            appear_t=20+i*18
            if t>appear_t:
                self.word_alpha[i]=min(self.word_alpha[i]+3, 55)
                self.word_y_off[i]+=0.08
            if self.word_alpha[i]>0:
                wa=ca(self.word_alpha[i])
                ws=font.render(word,True,col); ws.set_alpha(wa)
                screen.blit(ws,(wx-ws.get_width()//2, int(wy+self.word_y_off[i])))

        self._draw_student_silhouette(t)
        self._draw_phone_screen(t)

        if t>90:
            for i,(msg,col) in enumerate(self.unsent):
                appear_t=90+i*38
                if t>appear_t: self.unsent_alpha[i]=min(self.unsent_alpha[i]+4,180)
                if self.unsent_alpha[i]>0:
                    ua=self.unsent_alpha[i]
                    bub=pygame.Surface((300,32),pygame.SRCALPHA)
                    pygame.draw.rect(bub,(25,20,35,ca(ua)),(0,0,300,32),border_radius=7)
                    ms=F16.render(msg,True,col); ms.set_alpha(ca(ua))
                    bub.blit(ms,(150-ms.get_width()//2,7))
                    screen.blit(bub,(W//2+30, H//2-90+i*40))
            if t>95:
                ul_a=clamp((t-95)*4,0,100)
                ul=F13.render("UNSENT  (4)",True,(55,50,65)); ul.set_alpha(ca(ul_a))
                screen.blit(ul,(W//2+120,H//2-110))

        if t>170:
            sa=clamp((t-170)*3,0,160)
            txt_bilingual(screen,"koi nahi sunta.","[no one hears]",
                         F22,F13,(90,82,95),(55,50,62),W//2,H-80,sa)
        if t>210:
            sa2=clamp((t-210)*3,0,130)
            txt(screen,"lekin koi hai.",F18,lc((60,55,70),TEAL,clamp((t-210)*0.015,0,1)),W//2,H-52,sa2)
        if t>250:
            sa3=clamp((t-250)*4,0,120)
            txt(screen,"you do not have to carry this alone.",F16,MIDGRAY,W//2,H-26,sa3)

        if t==1 and not self._heart: sfx('piano_break',0.35); self._heart=True
        if t==30 and not self._piano: sfx('piano_break',0.35); self._piano=True

        red_w=clamp(t*0.25,0,28)
        dramatic_overlay((30,0,0),red_w)
        blue_w=clamp((t-40)*0.2,0,20)
        dramatic_overlay((0,5,25),blue_w)

        # Deepest blue shift — the bottom
        color_grade((0, 3, 40), 35)

        film_grain(38); chromatic(3); scanlines(24); vignette(160); dust(); letterbox()
        if t>160: hint(t)
        if t>300: self.done=True

# ══════════════════════════════════════════════════════════════════════
# SCENE XI  —  EPILOGUE
# ══════════════════════════════════════════════════════════════════════
class SceneEpilogue(Scene):
    def __init__(self):
        super().__init__()
        self.lines=[
            ("millions of students.",              CREAM, 30),
            ("same pressure.",                     CREAM, 70),
            ("same parents.",                      CHAI2, 100),
            ("same 3am.",                          GRAY,  130),
            ("same chai.",                         CHAI,  158),
            ("",                                   CREAM, 185),
            ("you are not your rank.",              SAFFRON,195),
            ("",                                   CREAM, 232),
            ("but also — the system is broken.",   RED_EX,242),
            ("and you already knew that.",         MIDGRAY,282),
        ]
        self.alphas=[0]*len(self.lines)
        self._bloom=False; self._final=False

    def update(self):
        t=self.t; self.t+=1
        screen.fill((2,2,4))

        if t>26:
            fa=ca(clamp((t-40)*2,0,110))
            bar_y=H-22
            pygame.draw.rect(screen,(*SAFFRON,fa),(0,bar_y,W,3))
            pygame.draw.rect(screen,(*WHITE,fa),(0,bar_y+3,W,3))
            pygame.draw.rect(screen,(*GREEN_I,fa),(0,bar_y+6,W,3))

        ly=H//2-180; lsp=42
        for i,(line,col,delay) in enumerate(self.lines):
            if t>delay: self.alphas[i]=min(self.alphas[i]+4,205 if line else 0)
            if self.alphas[i]>0 and line:
                if i==6: s=F36.render(line,True,SAFFRON)
                elif i==8: s=F28.render(line,True,RED_EX)
                else: s=F22.render(line,True,col)
                s.set_alpha(ca(self.alphas[i]))
                blit_c(screen,s,W//2,ly+i*lsp)

        if t>208:
            fa2=clamp((t-320)*2,0,160)
            txt(screen,"for every student who kept going.",F18,(90,85,100),W//2,H-145,fa2)
            pygame.draw.line(screen,(*MIDGRAY,ca(fa2)),(W//2-150,H-128),(W//2+150,H-128),1)

        if t>290:
            rc_a=clamp((t-290)*3,0,210)
            rc=pygame.Surface((500,90),pygame.SRCALPHA)
            pygame.draw.rect(rc,(20,18,28,ca(rc_a)),(0,0,500,90),border_radius=6)
            pygame.draw.rect(rc,(50,45,60,ca(rc_a//2)),(0,0,500,90),1,border_radius=6)
            r1=F14.render("if you or someone you know is struggling —",True,(110,105,120)); r1.set_alpha(ca(rc_a)); rc.blit(r1,(250-r1.get_width()//2,10))
            r2=F16.render("iCall  9152987821",True,TEAL); r2.set_alpha(ca(rc_a)); rc.blit(r2,(250-r2.get_width()//2,32))
            r3=F16.render("Vandrevala Foundation  1860-2662-345",True,CHAI2); r3.set_alpha(ca(rc_a)); rc.blit(r3,(250-r3.get_width()//2,54))
            r4=F13.render("(free · 24/7 · confidential)",True,(70,65,80)); r4.set_alpha(ca(rc_a//2)); rc.blit(r4,(250-r4.get_width()//2,74))
            screen.blit(rc,(W//2-250,H-115))

        if t>253:
            te=clamp((t-390)*2,0,200)
            txt(screen,"— THE END —",F48,CREAM,W//2,H-170,te)

        if t>40 and not self._bloom: sfx('piano_resolve',0.5); self._bloom=True

        # Color grade: warm amber epilogue
        color_grade((20, 8, 0), 14)

        scanlines(20); chromatic(2); vignette(140); film_grain(24); dust(); letterbox()
        if t>71: hint(t)

# ══════════════════════════════════════════════════════════════════════
# CHAPTER CARDS
# ══════════════════════════════════════════════════════════════════════
class ChapterCard(Scene):
    def __init__(self,num,title,sub="",stat="",stat_src=""):
        super().__init__()
        self.num=num; self.title=title; self.sub=sub
        self.stat=stat; self.stat_src=stat_src
        self._burst=False

    def update(self):
        t=self.t; self.t+=1
        screen.fill((2,2,4))

        # Ambient glow behind title — color depends on chapter number
        glow_cols={'I':(80,30,0),'II':(0,30,80),'III':(60,0,0),
                   'IV':(0,40,20),'V':(0,10,60),'VI':(60,30,0),
                   'VII':(30,0,60),'VIII':(0,50,50),'IX':(50,30,0),'X':(0,0,50)}
        gc=glow_cols.get(self.num,(30,20,10))
        glow_a=clamp(t*2,0,35)
        glow=pygame.Surface((W,H),pygame.SRCALPHA)
        pygame.draw.ellipse(glow,(*gc,glow_a),(W//2-350,H//2-200,700,400))
        screen.blit(glow,(0,0))

        # Animated horizontal lines expanding outward
        a1=clamp(t*5,0,255)
        a2=clamp((t-12)*6,0,210)
        a3=clamp((t-24)*5,0,160)

        line_prog=clamp(t/14,0,1); line_hw=int(easeout(line_prog)*200)
        if a2>0:
            pygame.draw.line(screen,(*GRAY,ca(a2)),(W//2-line_hw,H//2-38),(W//2+line_hw,H//2-38),1)
            pygame.draw.line(screen,(*GRAY,ca(a2//2)),(W//2-line_hw,H//2+62),(W//2+line_hw,H//2+62),1)

        # Chapter number
        if a1>0:
            ns=F22.render(self.num,True,(70,65,80)); ns.set_alpha(ca(a1))
            blit_c(screen,ns,W//2,H//2-58)

        # Title with subtle impact shake on first frame
        shake_x=0
        if t<4: shake_x=random.randint(-3,3)
        if a2>0:
            ts=F56.render(self.title,True,WHITE); ts.set_alpha(ca(a2))
            blit_c(screen,ts,W//2+shake_x,H//2+4)

        # Subtitle — fade in after title
        if a3>0 and self.sub:
            ss=F16.render(self.sub,True,(105,100,118)); ss.set_alpha(ca(a3))
            blit_c(screen,ss,W//2,H//2+50)

        # Stat line
        if self.stat and t>45:
            sa=clamp((t-45)*6,0,160)
            txt(screen,self.stat,F13,MIDGRAY,W//2,H//2+92,sa)
            if self.stat_src:
                txt(screen,self.stat_src,F13,(55,50,62),W//2,H//2+110,ca(sa*0.6))

        # Particle burst when title appears
        if t==14 and not self._burst:
            for _ in range(18):
                ps.emit(W//2,H//2,(4 if _<9 else 2),GRAY,'rise',sz=1.5,spd=random.uniform(0.5,2.5))
            self._burst=True

        film_grain(22); chromatic(2); scanlines(20); vignette(150); dust(); letterbox()
        if t>35: hint(t)
        if t>91: self.done=True

# ══════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════
SCENE_LABELS = [
    (0,  "Title"),
    (1,  "Chapter I: 5 AM"),
    (2,  "Scene: 5 AM"),
    (3,  "Chapter II: The Classroom"),
    (4,  "Scene: Classroom"),
    (5,  "Chapter III: Report Card"),
    (6,  "Scene: Report Card"),
    (7,  "Chapter IV: The Factory"),
    (8,  "Scene: Coaching"),
    (9,  "Chapter V: 3:47 AM"),
    (10, "Scene: 3 AM"),
    (11, "Chapter VI: Exam Day"),
    (12, "Scene: Exam"),
    (13, "Chapter VII: Result Day"),
    (14, "Scene: Result"),
    (15, "Chapter VIII: The Call"),
    (16, "Scene: Phone Call"),
    (17, "Chapter IX: The Friend"),
    (18, "Scene: The Friend"),
    (19, "Chapter X: The Edge"),
    (20, "Scene: The Edge"),
    (21, "Epilogue"),
]

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    if ARGS.list:
        print("Available scene indices:")
        for idx,label in SCENE_LABELS:
            print(f"  {idx:3d}  {label}")
        sys.exit(0)

    scenes=[
        SceneTitle(),                                                          # 0
        ChapterCard("I","5:00 AM","the alarm never sleeps",
                    "1 in 3 students sleep < 6 hrs during board prep","ASER 2023"),  # 1
        Scene5AM(),                                                            # 2
        ChapterCard("II","THE CLASSROOM","day 247 of 300",
                    "Only 7% of JEE aspirants clear the exam","JEE Advanced 2023"), # 3
        SceneClassroom(),                                                      # 4
        ChapterCard("III","THE REPORT CARD","91% mein IIT nahi hoga"),        # 5
        SceneReportCard(),                                                     # 6
        ChapterCard("IV","THE FACTORY","1.4 million processed annually",
                    "~10,000 student suicides annually in India","NCRB 2022"), # 7
        SceneCoaching(),                                                       # 8
        ChapterCard("V","3:47 AM","the quietest hour"),                        # 9
        Scene3AM(),                                                            # 10
        ChapterCard("VI","EXAM DAY","do not look up"),                         # 11
        SceneExam(),                                                           # 12
        ChapterCard("VII","RESULT DAY","the server was down"),                 # 13
        SceneResult(),                                                         # 14
        ChapterCard("VIII","THE CALL","two words. enough."),                   # 15
        SceneCall(),                                                           # 16
        ChapterCard("IX","THE FRIEND","one small thing. it matters."),         # 17
        SceneFriend(),                                                         # 18
        ChapterCard("X","THE EDGE","4:12 AM  ·  alone"),                      # 19
        SceneEdge(),                                                           # 20
        SceneEpilogue(),                                                       # 21
    ]

    # Handle --scene jump
    start_idx = clamp(ARGS.scene, 0, len(scenes)-1)
    if start_idx > 0:
        print(f"[v7+] Jumping to scene {start_idx}: {SCENE_LABELS[start_idx][1]}")

    idx=start_idx; fade=None; fading=False
    sfx('whoosh',0.3)

    # Pre-warm caches
    for _v in (130,135,140,150,155,160): vignette(_v)
    for _s in (18,20,22,24): scanlines(_s)
    chromatic(2); chromatic(3)

    while True:
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: ambient_stop_all(); pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN and ev.key==pygame.K_ESCAPE:
                ambient_stop_all(); pygame.quit(); sys.exit()
            if ev.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                if fading and not fade.done:
                    fade.done=True
                elif not fading:
                    scenes[idx].handle(ev)

        scenes[idx].update()
        ps.tick(screen)

        if scenes[idx].done and not fading and idx<len(scenes)-1:
            fading=True
            fade=make_transition(idx)
            ambient_stop_all()  # clean up ambient per scene

        if fading:
            fade.draw()
            if fade.done: idx+=1; fading=False; fade=None

        pygame.display.flip(); clock.tick(FPS)

if __name__=="__main__":
    main()