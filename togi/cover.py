"""Viral-style 9:16 cover for a TOGI clip.

  python3 togi/cover.py SECTION.mp4 "HOOK TEXT" OUT.jpg [--ref togi/assets/togi_ref.npy]

1. samples frames, finds faces (YuNet) and keeps only TOGI (SFace similarity to the reference face),
2. picks the biggest, sharpest TOGI face,
3. cuts him out (rembg u2net_human_seg) and puts him big at the bottom with a white outline and shadow
   over a blurred, darkened, punchy version of the same frame,
4. writes the hook in huge Anton caps on top, white with a black stroke; "TOGI", numbers and $ amounts in yellow.
Falls back to the best face of anyone (or the sharpest frame) when no TOGI face is found, and says so.
"""
import argparse, os, re, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
FONT = os.path.join(ROOT, 'assets', 'Anton-Regular.ttf')
YUNET = os.path.join(ROOT, 'models', 'yunet.onnx')
SFACE = os.path.join(ROOT, 'models', 'sface.onnx')
REF = os.path.join(ROOT, 'assets', 'togi_ref.npy')
YELLOW = (255, 214, 0)


def frames(path, n=48):
    cap = cv2.VideoCapture(path)
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / max(cap.get(cv2.CAP_PROP_FPS), 1)
    out = []
    for i in range(n):
        t = 0.4 + (dur - 0.8) * i / max(n - 1, 1)
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if ok:
            out.append((t, fr))
    cap.release()
    return out


def faces(fr, det, rec):
    h, w = fr.shape[:2]
    det.setInputSize((w, h))
    _, f = det.detect(fr)
    res = []
    for x in ([] if f is None else f):
        feat = None
        if rec is not None:
            try:
                feat = rec.feature(rec.alignCrop(fr, x))
            except cv2.error:
                feat = None
        res.append((x, feat))
    return res


def embed_ref(frame_path, out=REF):
    fr = cv2.imread(frame_path)
    det = cv2.FaceDetectorYN.create(YUNET, '', (fr.shape[1], fr.shape[0]), 0.6)
    rec = cv2.FaceRecognizerSF.create(SFACE, '')
    fs = faces(fr, det, rec)
    if not fs:
        sys.exit('no face in reference frame')
    x, feat = max(fs, key=lambda z: z[0][2] * z[0][3])
    np.save(out, feat)
    print('reference saved', out)


def pick(path, ref):
    det = cv2.FaceDetectorYN.create(YUNET, '', (640, 360), 0.7)
    rec = cv2.FaceRecognizerSF.create(SFACE, '') if os.path.exists(SFACE) else None
    best, best_any = None, None
    for t, fr in frames(path):
        for x, feat in faces(fr, det, rec):
            fx, fy, fw, fh = [int(v) for v in x[:4]]
            if fw < fr.shape[1] * 0.06:
                continue
            crop = fr[max(fy, 0):fy + fh, max(fx, 0):fx + fw]
            if crop.size == 0:
                continue
            sharp = cv2.Laplacian(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
            score = fw * min(sharp, 400) ** 0.5 * float(x[14])
            sim = rec.match(ref, feat, cv2.FaceRecognizerSF_FR_COSINE) if (rec is not None and ref is not None and feat is not None) else None
            cand = (score, t, fr, (fx, fy, fw, fh), sim)
            if best_any is None or score > best_any[0]:
                best_any = cand
            if sim is not None and sim >= 0.36 and (best is None or score > best[0]):
                best = cand
    return best, best_any


def cutout(fr, box):
    from rembg import new_session, remove
    fx, fy, fw, fh = box
    h, w = fr.shape[:2]
    x0, x1 = max(int(fx - fw * 1.9), 0), min(int(fx + fw * 2.9), w)
    y0, y1 = max(int(fy - fh * 0.9), 0), min(int(fy + fh * 5.0), h)
    crop = cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2RGB)
    sess = new_session('u2net_human_seg')
    rgba = remove(Image.fromarray(crop), session=sess, post_process_mask=True)
    return rgba, (fx - x0, fy - y0, fw, fh)


def outline(rgba, px=14):
    a = rgba.split()[3]
    grown = a.filter(ImageFilter.MaxFilter(px * 2 + 1))
    white = Image.new('RGBA', rgba.size, (255, 255, 255, 0))
    white.putalpha(grown)
    shadow = Image.new('RGBA', rgba.size, (0, 0, 0, 0))
    shadow.putalpha(grown.filter(ImageFilter.GaussianBlur(px * 2)).point(lambda v: int(v * 0.8)))
    out = Image.new('RGBA', rgba.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (0, 0))
    out.alpha_composite(white)
    out.alpha_composite(rgba)
    return out


def background(fr):
    img = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    s = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    img = img.crop(((img.width - W) // 2, (img.height - H) // 2, (img.width - W) // 2 + W, (img.height - H) // 2 + H))
    img = img.filter(ImageFilter.GaussianBlur(22))
    img = ImageEnhance.Color(img).enhance(1.5)
    img = ImageEnhance.Brightness(img).enhance(0.5)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 0.8
    arr = (np.asarray(img).astype(np.float32) * np.clip(v, 0.25, 1)[..., None]).astype(np.uint8)
    return Image.fromarray(arr).convert('RGBA')


def wrap(words, font, maxw, draw):
    lines, cur = [], []
    for w in words:
        test = ' '.join(cur + [w])
        if cur and draw.textlength(test, font=font) > maxw:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def text_block(canvas, hook, top=150, maxw=980, max_h=640):
    draw = ImageDraw.Draw(canvas)
    words = hook.upper().split()
    for size in range(190, 80, -6):
        font = ImageFont.truetype(FONT, size)
        lines = wrap(words, font, maxw, draw)
        lh = int(size * 1.08)
        if len(lines) <= 3 and lh * len(lines) <= max_h:
            break
    hot = lambda w: 'TOGI' in w or bool(re.search(r'[$\d]', w))
    y = top
    stroke = max(size // 11, 8)
    for ln in lines:
        widths = [draw.textlength(w, font=font) for w in ln]
        space = draw.textlength(' ', font=font)
        x = (W - (sum(widths) + space * (len(ln) - 1))) / 2
        for w, wd in zip(ln, widths):
            draw.text((x + 6, y + 8), w, font=font, fill=(0, 0, 0, 160), stroke_width=stroke, stroke_fill=(0, 0, 0, 160))
            draw.text((x, y), w, font=font, fill=YELLOW if hot(w) else (255, 255, 255), stroke_width=stroke, stroke_fill=(0, 0, 0))
            x += wd + space
        y += lh
    return y


def make(section, hook, out, ref_path=REF):
    ref = np.load(ref_path) if os.path.exists(ref_path) else None
    best, best_any = pick(section, ref)
    who = 'togi'
    if best is None:
        best, who = best_any, 'anyone'
    if best is None:
        cap = cv2.VideoCapture(section)
        cap.set(cv2.CAP_PROP_POS_MSEC, 1000)
        _, fr = cap.read()
        canvas = background(fr)
        text_block(canvas, hook)
        canvas.convert('RGB').save(out, quality=92)
        print('cover (no face) ->', out)
        return 'none'
    _, t, fr, box, sim = best
    canvas = background(fr)
    rgba, fbox = cutout(fr, box)
    # scale so the face is ~40% of the frame width, place face centre at x=540, y=1180
    s = (W * 0.40) / fbox[2]
    rgba = rgba.resize((max(int(rgba.width * s), 1), max(int(rgba.height * s), 1)), Image.LANCZOS)
    fcx, fcy = (fbox[0] + fbox[2] / 2) * s, (fbox[1] + fbox[3] / 2) * s
    subj = outline(rgba, px=14)
    ox, oy = int(W / 2 - fcx), int(1180 - fcy)
    canvas.alpha_composite(subj, (ox, oy)) if ox >= 0 and oy >= 0 else canvas.paste(subj, (ox, oy), subj)
    text_block(canvas, hook)
    canvas.convert('RGB').save(out, quality=92)
    print('cover ->', out, '| face of', who, '| t=%.1fs' % t, '| sim', None if sim is None else round(float(sim), 2))
    return who


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('section')
    ap.add_argument('hook', nargs='?')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--ref', default=REF)
    ap.add_argument('--make-ref', action='store_true', help='section is a frame image: save its biggest face as the TOGI reference')
    a = ap.parse_args()
    if a.make_ref:
        embed_ref(a.section, a.ref)
    else:
        make(a.section, a.hook, a.out, a.ref)
