import sys; from PIL import Image, ImageDraw
out, cols, *fs = sys.argv[1:]; cols = int(cols); ims = [Image.open(f).convert("RGB") for f in fs]; w, h = ims[0].size; k = min(1, 960 / w); w, h = int(w * k), int(h * k)
s = Image.new("RGB", (w * cols, h * -(-len(ims) // cols)))
for i, im in enumerate(ims): s.paste(im.resize((w, h)), (i % cols * w, i // cols * h)); ImageDraw.Draw(s).text((i % cols * w + 8, i // cols * h + 6), fs[i].split("/")[-1][:-4], fill="white")
s.save(out)
