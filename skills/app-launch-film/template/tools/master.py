# Loudness master for a delivery render: measure, apply static gain toward -16 LUFS, limit at -4 dBFS sample peak so the AAC true peak lands under -1 dBTP,
# copy the picture untouched. Usage: python tools/master.py renders/in.mp4 renders/out.mp4
import json, re, subprocess, sys

src, dst = sys.argv[1], sys.argv[2]


def measure(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    tail = err[err.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1))
    P = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
    return I, P


I, P = measure(src)
gain = -15.2 - I  # sparse transient effects: more gain only squashes the clicks (-13.8 gave +0.4 LU)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "copy",
                "-af", f"volume={gain:.2f}dB,alimiter=limit=0.63:attack=1:release=80:level=false",
                "-c:a", "aac", "-b:a", "256k", dst], check=True)
I2, P2 = measure(dst)
print(json.dumps({"in": {"I": I, "peak": P}, "gain_db": round(gain, 2), "out": {"I": I2, "peak": P2}}))
