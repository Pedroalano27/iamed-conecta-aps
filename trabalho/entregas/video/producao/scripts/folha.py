"""Folha de contato de um MP4: python folha.py arquivo.mp4 saida.png t1 t2 ..."""
import sys
from lib_video import ff
src, out, *ts = sys.argv[1:]
sel = "+".join(f"eq(n\,{int(float(t)*30)})" for t in ts)
ff("-i", src, "-vf", f"select='{sel}',scale=330:-1,tile={len(ts)}x1", "-frames:v", "1", "-fps_mode", "passthrough", out)
