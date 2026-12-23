"""Colab 端：装 Blender → 试渲测速 → 分段渲整片。渲染在独立进程里跑；本脚本重跑一次即可续上。
环境变量 TEST="帧表" SEGS="0-385 386-647" SIZE="1920 1080 32" LIMIT_MIN"""
import glob, hashlib, json, os, subprocess, sys, tarfile, time
T0 = time.time(); ROOT = "/content/film"; OUT = "/content/frames"; PARTS = "/content/parts"; os.makedirs(OUT, exist_ok=True); os.makedirs(PARTS, exist_ok=True)
LIMIT = float(os.environ.get("LIMIT_MIN", "240")) * 60; SIZE = os.environ["SIZE"].split(); SEGS = os.environ["SEGS"].split()
URL, SHA = "https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz", "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe"
def sh(c): subprocess.run(c, check=True)
if not glob.glob("/content/blender/*/blender"):
    sh(["curl", "-fsSL", "--retry", "3", "-o", "/content/b.tar.xz", URL])
    if hashlib.sha256(open("/content/b.tar.xz", "rb").read()).hexdigest() != SHA: raise SystemExit("checksum mismatch")
    with tarfile.open("/content/b.tar.xz") as t: t.extractall("/content/blender", filter="data")
    sh(["apt-get", "-qq", "install", "-y", "libxi6", "libxkbcommon0", "libxxf86vm1", "libxfixes3", "libsm6", "libgl1", "libegl1"])
exe = glob.glob("/content/blender/*/blender")[0]
with tarfile.open("/content/film.tar.gz") as t: t.extractall(ROOT, filter="data")
json.dump({"file_format_version": "1.0.0", "ICD": {"library_path": "/usr/lib64-nvidia/libEGL_nvidia.so.0"}}, open("/content/nv_egl.json", "w"))
env = {**os.environ, "__EGL_VENDOR_LIBRARY_FILENAMES": "/content/nv_egl.json", "LD_LIBRARY_PATH": "/usr/lib64-nvidia:" + os.environ.get("LD_LIBRARY_PATH", "")}
print("SETUP", round(time.time() - T0), "s", subprocess.getoutput("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; nproc; free -g | sed -n 2p"), flush=True)
def start(fr, name): return subprocess.Popen([exe, "-b", "--factory-startup", "--gpu-backend", "opengl", "--python-exit-code", "1", "-P", f"{ROOT}/film.py", "--", OUT, fr, *SIZE], env=env, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=open(f"/content/{name}.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
def stamps(name): return [(int(a[1]), float(a[2])) for a in (l.split() for l in open(f"/content/{name}.log", errors="ignore")) if a[:1] == ["FRAME"] and len(a) > 2]
def bad(name): return [l.strip()[:300] for l in open(f"/content/{name}.log", errors="ignore") if ("rror" in l or ", in " in l) and "Deprec" not in l][:8]
packed = set(json.load(open("/content/packed.json"))) if os.path.exists("/content/packed.json") else set()
def pack(final=False):                                                          # 写完超过 20 秒的帧才打包，避免半张图
    fs = [f for f in sorted(glob.glob(f"{OUT}/*.png")) if os.path.basename(f) not in packed and (final or time.time() - os.path.getmtime(f) > 20)]
    if fs and (final or len(fs) >= 30):
        k = len(glob.glob(f"{PARTS}/*.tar")); q = f"{PARTS}/{k:03d}.tar"
        with tarfile.open(q + ".tmp", "w") as t: [t.add(f, arcname=os.path.basename(f)) for f in fs]
        os.rename(q + ".tmp", q); packed.update(map(os.path.basename, fs)); json.dump(sorted(packed), open("/content/packed.json", "w")); print(f"PART {k:03d} {len(fs)} 帧", flush=True)
ok = True
if os.environ.get("TEST"):
    p = start(os.environ["TEST"], "test"); seen = 0
    while p.poll() is None and time.time() - T0 < LIMIT:
        time.sleep(3); s = stamps("test")
        for x in s[seen:]: print("TEST 帧 %d  %.1f 秒  [%.1f 分]" % (*x, (time.time() - T0) / 60), flush=True)
        seen = len(s)
    ok = p.poll() == 0; print("TEST 结束", p.poll(), bad("test"), flush=True); pack(True)
if ok:
    ps = [(start(g, f"seg{i}"), f"seg{i}", g) for i, g in enumerate(SEGS)]; last = 0
    while any(p.poll() is None for p, *_ in ps):
        time.sleep(10); pack()
        if time.time() - last > 60:
            last = time.time(); print("PROGRESS %d 帧 [%.1f 分]" % (len(glob.glob(f"{OUT}/*.png")), (time.time() - T0) / 60), *("%s 近10帧 %.1f 秒" % (g, sum(x[1] for x in stamps(n)[-10:]) / max(1, len(stamps(n)[-10:]))) for p, n, g in ps), flush=True)
        if time.time() - T0 > LIMIT: [p.terminate() for p, *_ in ps]; print("TIME LIMIT", flush=True); break
    for p, n, g in ps: p.wait(); print("SEG", g, "exit", p.returncode, len(stamps(n)), bad(n), flush=True)
    for f in glob.glob(f"{OUT}/*.png"):                                          # 半张图不打包
        if os.path.basename(f) not in packed and not open(f, "rb").read()[-8:-4] == b"IEND": os.remove(f)
    pack(True)
open("/content/parts/DONE", "w").write(str(len(glob.glob(f"{PARTS}/*.tar")))); print("ALL DONE", len(packed), "帧", flush=True)
