"""V008 picture: only shot s6a (frames 638-663, Adria on camera, 'Every team is different,') is rebuilt, from the new take.
Source = scripts/match_take8.py output (new take registered onto the V007 framing + tone-matched to the old A05 source), then the
SAME V006/V007 A05 grade (A05.cube + face lift through a soft face mask measured on the new take), same 30 fps conversion,
no zoom (as V007). Lip sync: source in-point = reel time - OFFSET (the audio offset of voice_edl8)."""
import os, sys, json, subprocess
sys.path.insert(0, '/tmp/ose8/v8'); import voice_edl8 as V8
FPS = 30; G = '/tmp/ose8/grade'; SRC = '/tmp/ose8/src/05_Adria_Custom_Program_V8.mp4'; OUT = '/tmp/ose8/pic'
A, B = 638, 664
def cmd(out):
    si = A / FPS - V8.OFFSET; n = B - A
    fc = (f'[0:v]fps={FPS},scale=1080:1920:flags=lanczos,split=2[p][q];[p]lut3d={G}/A05V8.cube,format=gbrp[x];[q]lut3d={G}/A05V8_lift.cube,format=gbrp[y];'
          f'[1:v]format=gray,format=gbrp[m];[x][y][m]maskedmerge,format=yuv420p[v]')
    return si, ['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(si - 0.001, 0):.4f}', '-t', f'{n / FPS + 0.3:.3f}', '-i', SRC,
                '-loop', '1', '-framerate', str(FPS), '-i', f'{G}/A05V8_face.png', '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n), '-an',
                '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-r', str(FPS), out]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); si, c = cmd(f'{OUT}/s6a.mp4'); subprocess.run(c, check=True)
    n = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0',
                        f'{OUT}/s6a.mp4'], capture_output=True, text=True).stdout.strip()
    print(f's6a from take {si:.3f}-{si + (B - A) / FPS:.3f} s, frames {n} (expected {B - A})')
