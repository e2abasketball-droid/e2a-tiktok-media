"""Graphics + subtitles for Version A/B, composited over pic_<V>.mp4 with the master audio.
usage: gfx.py A|B [nosubs] [nomusic] [preview t0 t1]"""
import sys, os, subprocess, numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V = sys.argv[1]; NOSUBS = 'nosubs' in sys.argv; NOMUSIC = 'nomusic' in sys.argv
FPS, W, H = 30, 1080, 1920
DUR = {'A': 38.0, 'B': 31.0}[V]; NF = round(DUR*FPS)
ANTON = '/tmp/ose6/gfx/Anton.ttf'; INTER_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
INTER_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTER_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
GOLD = (201, 162, 77); WHITE = (255, 255, 255); NAVY = (11, 28, 61)
LOG = '/mnt/project-files/E2A_X_OSE_SPAIN_TEAM_TOURS/V001/logos/'
@lru_cache(None)
def font(p, s): return ImageFont.truetype(p, s)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x)**3
def text_layer(lines, fnt, size, track=0, shadow=10, sh_op=150, lead=1.12, align='c'):
    """lines: list of list of (word, color). returns RGBA image tightly sized (with shadow margin)."""
    f = font(fnt, size); sp = f.getlength(' ')
    def wlen(w): return f.getlength(w) + track*max(len(w)-1, 0)
    widths = [sum(wlen(w) for w, c in L) + (sp+track*4 if track else sp)*(len(L)-1) for L in lines]
    asc, desc = f.getmetrics(); lh = int(size*lead); m = shadow*3
    im = Image.new('RGBA', (int(max(widths))+2*m, lh*len(lines)+2*m), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, L in enumerate(lines):
        x = m + ((max(widths)-widths[i])/2 if align == 'c' else 0); y = m + i*lh
        for w, c in L:
            if track:
                for ch in w: d.text((x, y), ch, font=f, fill=c); x += f.getlength(ch) + track
                x += sp + track*3
            else: d.text((x, y), w, font=f, fill=c); x += wlen(w) + sp
    if shadow:
        a = im.split()[3].filter(ImageFilter.GaussianBlur(shadow)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: v*sh_op//255)); sh = Image.alpha_composite(Image.new('RGBA', im.size, (0, 0, 0, 0)), sh)
        out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.alpha_composite(sh, (0, 4)); out.alpha_composite(im); return out
    return im
def put(fr, im, cx, cy, op=1.0, scale=1.0):
    if op <= 0.003: return
    if scale != 1.0: im = im.resize((max(1, int(im.width*scale)), max(1, int(im.height*scale))), Image.BICUBIC)
    if op < 1: a = im.split()[3].point(lambda v: int(v*op)); im = im.copy(); im.putalpha(a)
    fr.alpha_composite(im, (int(cx-im.width/2), int(cy-im.height/2)))
# ---------- subtitles: phrase groups timed on the real voice (energy-snapped), script spelling, gold key words ----------
def wrap(txt, keys, fnt, size, maxw=900):
    f = font(fnt, size); words = txt.split(); lines = [[]]
    for w in words:
        trial = ' '.join(x for x, _ in lines[-1] + [(w, 0)])
        if lines[-1] and f.getlength(trial) > maxw: lines.append([])
        lines[-1].append((w, GOLD if w.strip('.,?!"').upper() in keys else WHITE))
    if len(lines) == 2 and len(lines[1]) == 1 and len(lines[0]) > 2: lines[1].insert(0, lines[0].pop())  # no widows
    return lines
SUBS = {'A': [
 (1.05, 2.63, 'Are you ready for European basketball?', {'EUROPEAN', 'BASKETBALL'}),
 (3.05, 4.73, 'You might be the best player on your team,', set()),
 (4.83, 6.91, 'but how would you perform against European competition?', {'EUROPEAN', 'COMPETITION'}),
 (7.35, 9.50, 'Your team might dominate at home,', {'HOME'}),
 (9.75, 11.77, 'but Europe plays a different game.', {'EUROPE'}),
 (12.18, 13.22, 'Different systems.', set()), (13.32, 14.54, 'Faster decisions.', set()),
 (14.70, 15.88, 'A bigger challenge.', {'BIGGER', 'CHALLENGE'}),
 (16.17, 18.04, "It's not about how many points you score.", set()),
 (18.31, 19.60, "It's about how fast you", set()),
 (22.00, 23.92, 'Together with OSE Barcelona,', {'OSE', 'BARCELONA'}),
 (24.04, 26.91, 'E2A is bringing international teams to Spain.', {'SPAIN'}),
 (27.14, 27.99, 'Train together.', set()), (28.09, 29.70, 'Face local Spanish clubs.', set()),
 (29.80, 31.75, 'Live European basketball.', {'EUROPEAN', 'BASKETBALL'}),
 (32.01, 33.67, 'Bring your team to Spain.', {'SPAIN'})],
 'B': [
 (0.35, 2.03, 'You might be the best player on your team,', set()),
 (2.13, 4.21, 'but how would you perform against European competition?', {'EUROPEAN', 'COMPETITION'}),
 (4.60, 5.65, 'Different systems.', set()), (5.74, 6.97, 'Faster decisions.', set()),
 (7.13, 8.30, 'A bigger challenge.', {'BIGGER', 'CHALLENGE'}),
 (8.60, 9.90, "It's about how fast you", set()),
 (12.30, 14.21, 'Together with OSE Barcelona,', {'OSE', 'BARCELONA'}),
 (14.33, 17.20, 'E2A is bringing international teams to Spain.', {'SPAIN'}),
 (17.43, 18.28, 'Train together.', set()), (18.38, 20.00, 'Face local Spanish clubs.', set()),
 (20.35, 21.93, 'Are you ready for European basketball?', {'EUROPEAN', 'BASKETBALL'}),
 (22.35, 23.91, 'Bring your team to Spain.', {'SPAIN'})]}[V]
SUB_Y = 1345
sub_imgs = [text_layer(wrap(t, k, INTER_XB, 60), INTER_XB, 60, shadow=9, sh_op=170) for a, b, t, k in SUBS]
# ---------- titles ----------
def L(txt, c=WHITE): return [[(w, c) for w in txt.split()]]
T = {}
def T_(key, txt, fnt, size, c=WHITE, track=0, shadow=12):
    T[key] = text_layer(L(txt, c), fnt, size, track=track, shadow=shadow, sh_op=140)
T_('can', 'CAN YOUR TEAM', ANTON, 118); T_('handle', 'HANDLE', ANTON, 170); T_('europe', 'EUROPE?', ANTON, 236, GOLD)
T_('dgame', 'A DIFFERENT GAME', ANTON, 104, track=4)
for k in ('ADAPT', 'DECIDE', 'COMPETE'): T_(k, k, ANTON, 230 if V == 'A' else 250, GOLD if (k == 'COMPETE' and V == 'B') else WHITE, track=6)
T_('tours', 'SPAIN TEAM TOURS 2027', INTER_B, 46, GOLD, track=7, shadow=6)
T['bring'] = text_layer([[('BRING', WHITE), ('YOUR', WHITE), ('TEAM', WHITE)], [('TO', WHITE), ('SPAIN.', GOLD)]], ANTON, 132, track=2, shadow=12, sh_op=140, lead=1.05)
T_('dm', 'DM US "SPAIN"', INTER_XB, 66, NAVY, shadow=0)
T_('info', 'FOR TEAM TOUR INFORMATION', INTER_SB, 34, WHITE, track=4, shadow=6)
def lockup(h_e2a, gap=34):
    e = Image.open(LOG+'E2A_logo_2026_color.png').convert('RGBA'); e = e.crop(e.getbbox())
    o = Image.open(LOG+'OSE_Barcelona_white_transparent.png').convert('RGBA'); o = o.crop(o.getbbox())
    e = e.resize((int(e.width*h_e2a/e.height), h_e2a), Image.LANCZOS); oh = int(h_e2a*0.42)
    o = o.resize((int(o.width*oh/o.height), oh), Image.LANCZOS)
    x = text_layer(L('×'), INTER_SB, int(h_e2a*0.32), shadow=0)
    w = e.width + gap + x.width + gap + o.width; im = Image.new('RGBA', (w+40, h_e2a+40), (0, 0, 0, 0))
    im.alpha_composite(e, (20, 20)); im.alpha_composite(x, (20+e.width+gap, 20+(h_e2a-x.height)//2))
    im.alpha_composite(o, (20+e.width+2*gap+x.width, 20+(h_e2a-oh)//2))
    a = im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v*110//255); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a)
    out = Image.new('RGBA', im.size); out.alpha_composite(sh, (0, 4)); out.alpha_composite(im); return out
LOCK_TAG = lockup(118); LOCK_END = lockup(230)
dm_box = Image.new('RGBA', (T['dm'].width+56, T['dm'].height+10), (0, 0, 0, 0))
ImageDraw.Draw(dm_box).rounded_rectangle((0, 0, dm_box.width-1, dm_box.height-1), 18, fill=GOLD+(255,)); dm_box.alpha_composite(T['dm'], (28, 5))
def win(t, a, b, fin=0.18, fout=0.18):
    """opacity for an element shown in [a,b] with fades; returns (op, progress-in)"""
    if t < a or t > b: return 0.0, 0.0
    return min(ease((t-a)/fin), ease((b-t)/fout)), ease((t-a)/fin)
def frame(i):
    t = i/FPS; fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # hook title in phases
    ha = {'A': (0.10, 0.40, 0.72, 2.55, 2.85), 'B': (0.00, 0.20, 0.40, 1.05, 1.18)}[V]
    for key, t0, y in (('can', ha[0], 300), ('handle', ha[1], 440), ('europe', ha[2], 620)):
        op, p = win(t, t0, ha[4], 0.14 if V == 'B' else 0.22, ha[4]-ha[3])
        if op: put(fr, T[key], W/2, y - (1-p)*(26 if V == 'A' else 0), op, (1.18-0.18*p) if V == 'B' else 1.0)
    if V == 'A':   # A DIFFERENT GAME, drawn on as the music build starts
        op, p = win(t, 9.80, 11.80, 0.30, 0.30)
        if op:
            put(fr, T['dgame'], W/2, 560, op)
            d = ImageDraw.Draw(fr); lw = int(560*p); d.rectangle((W/2-lw/2, 640, W/2+lw/2, 646), fill=GOLD+(int(255*op),))
    stamps = {'A': [('ADAPT', 19.65, 20.12), ('DECIDE', 20.15, 21.05), ('COMPETE', 21.07, 21.95)],
              'B': [('ADAPT', 9.94, 10.42), ('DECIDE', 10.44, 11.34), ('COMPETE', 11.36, 12.25)]}[V]
    for k, a, b in stamps:
        op, p = win(t, a, b, 0.10, 0.10)
        if op: put(fr, T[k], W/2, 780 if V == 'A' else 900, op, 1.25-0.25*p if V == 'B' else 1.08-0.08*p)
    tag = {'A': (22.00, 26.90), 'B': (12.30, 17.20)}[V]
    op, p = win(t, *tag, 0.35, 0.35)
    if op: put(fr, LOCK_TAG, W/2, 300 - (1-p)*20, op)
    # end card
    e0 = {'A': 33.80, 'B': 24.10}[V]; end = DUR
    if t >= e0:
        op, p = win(t, e0+0.05, end, 0.40, 0.01); put(fr, LOCK_END, W/2, 560 - (1-p)*30, op)
        op, p = win(t, e0+0.40, end, 0.35, 0.01); put(fr, T['tours'], W/2, 790, op)
        op, p = win(t, e0+0.70, end, 0.35, 0.01); put(fr, T['bring'], W/2, 1030 + (1-p)*30, op)
        dmt = {'A': 35.30, 'B': 27.16}[V]
        op, p = win(t, dmt, end, 0.20, 0.01); put(fr, dm_box, W/2, 1300, op, 1.10-0.10*p)
        op, p = win(t, dmt+0.25, end, 0.30, 0.01); put(fr, T['info'], W/2, 1395, op)
    if not NOSUBS:
        for (a, b, txt, k), im in zip(SUBS, sub_imgs):
            op, p = win(t, a, b, 0.12, 0.10)
            if op: put(fr, im, W/2, SUB_Y + (1-p)*12, op)
    return fr
if __name__ == '__main__':
    if 'preview' in sys.argv:
        k = sys.argv.index('preview'); ts = [float(x) for x in sys.argv[k+1:]]
        for t in ts:
            bg = subprocess.run(['ffmpeg','-v','error','-ss',f'{t}','-i',f'/tmp/ose6/pic/pic_{V}.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgba','-'],capture_output=True).stdout
            im = Image.frombytes('RGBA', (W, H), bg); im.alpha_composite(frame(round(t*FPS))); im.convert('RGB').save(f'/tmp/ose6/gfx/prev_{V}_{t:.2f}.jpg', quality=88)
        sys.exit()
    tag = ('_nosubs' if NOSUBS else '') + ('_nomusic' if NOMUSIC else '')
    aud = f'/tmp/ose6/mix/{V}/' + ('master_nomusic.wav' if NOMUSIC else 'master.wav')
    out = f'/tmp/ose6/out/{V}{tag}.mp4'; os.makedirs('/tmp/ose6/out', exist_ok=True)
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-i',f'/tmp/ose6/pic/pic_{V}.mp4','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-i',aud,'-filter_complex','[0:v]format=gbrp[b];[1:v]format=gbrap[o];[b][o]overlay=format=gbrp:shortest=1,format=yuv420p[v]','-map','[v]','-map','2:a',
        '-c:v','libx264','-crf','16','-preset','slow','-profile:v','high','-pix_fmt','yuv420p','-r',str(FPS),
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-t',f'{DUR}',out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print('wrote', out, p.returncode)
