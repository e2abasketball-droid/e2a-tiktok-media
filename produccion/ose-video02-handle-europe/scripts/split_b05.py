"""V-B b05 brief dynamic split screen: top = coach + team overhead (G4401), bottom = team drill (G4384); slides open."""
import subprocess, sys
sys.path.insert(0, '/tmp/ose6/edit'); import tl, build
s1 = ('b05', 4.45, 5.50, 'G_DSCF4401', 0.40, 1.0, 1.0, None, ''); s2 = ('b05b', 4.45, 5.50, 'G_DSCF4384', 2.0, 1.0, 1.0, None, '')
n = round(5.50*30) - round(4.45*30)
fc = (f"[0:v]{build.vf(s1)},crop=1080:956:0:560[t];[1:v]{build.vf(s2)},crop=1080:956:0:560[b];"
      f"[t][b]vstack,pad=1080:1920:0:4:color=0x0B1C3D,format=yuv420p[v]")
subprocess.run(['ffmpeg','-v','error','-y','-ss','0.4','-t','1.6','-i',tl.path('G_DSCF4401'),'-ss','2.0','-t','1.6','-i',tl.path('G_DSCF4384'),
                '-filter_complex',fc,'-map','[v]','-frames:v',str(n),'-c:v','libx264','-crf','14','-r','30',
                '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','/tmp/ose6/pic/B/b05.mp4'],check=True)
