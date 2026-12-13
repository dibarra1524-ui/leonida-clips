"""Render picked TOGI moments into vertical 1080x1920 clips.

Reads togi/picks/<video>.json (written by the Claude picks run):
  [{"n": 1, "start": 812.4, "end": 858.0, "hook": "...", "caption": "...", "rating": 8, "why": "..."}]
For each pick without togi/out/<video>_<n>.mp4: download only that section,
reframe to 9:16 (face crop for one speaker, blurred-pad frame otherwise),
burn word-by-word captions from the transcript and the hook for the first 3 s.

  python3 togi/render.py transcribe AUDIO.m4a META.json   # -> transcripts/<id>.json + .txt
  python3 togi/render.py index                              # -> picks/index.json (read by the PC downloader)
  python3 togi/render.py render SECTION.mp4 VIDEO_ID N      # -> out/<id>_<n>.mp4 + .json
"""
import argparse, glob, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
FONT = 'DejaVu Sans'


def load(p, d=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return d


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                          '-show_entries', 'format=duration', '-of', 'json', path], capture_output=True, text=True).stdout
    j = json.loads(out)
    s = j['streams'][0]
    return s['width'], s['height'], float(j['format']['duration'])


def face_layout(path, dur):
    """Return ('crop', x_center_fraction) when one face dominates, else ('pad', None).

    Uses OpenCV's YuNet face model (togi/models/yunet.onnx); falls back to the Haar cascade, then to 'pad'."""
    try:
        import cv2
    except ImportError:
        return 'pad', None
    model = os.path.join(ROOT, 'models', 'yunet.onnx')
    yunet = None
    if os.path.exists(model) and hasattr(cv2, 'FaceDetectorYN'):
        try:
            yunet = cv2.FaceDetectorYN.create(model, '', (640, 360), 0.7)
        except Exception:
            yunet = None
    haar = None
    if yunet is None:
        try:
            haar = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            if haar.empty():
                return 'pad', None
        except Exception:
            return 'pad', None
    cap = cv2.VideoCapture(path)
    xs, hits, n = [], 0, 0
    t = 0.5
    while t < dur:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        t += max(dur / 24, 0.5)
        if not ok:
            continue
        n += 1
        small = cv2.resize(fr, (640, int(640 * fr.shape[0] / fr.shape[1])))
        if yunet is not None:
            yunet.setInputSize((small.shape[1], small.shape[0]))
            _, det = yunet.detect(small)
            faces = [] if det is None else [(d[0], d[1], d[2], d[3]) for d in det]
        else:
            g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            faces = [tuple(f) for f in haar.detectMultiScale(g, 1.1, 6, minSize=(40, 40))]
        if faces:
            hits += 1
            big = sorted(faces, key=lambda f: -f[2] * f[3])
            if len(big) > 1 and big[1][2] * big[1][3] > 0.5 * big[0][2] * big[0][3]:
                xs.append(None)     # two similar faces: a two-person shot
            else:
                f = big[0]
                xs.append((f[0] + f[2] / 2) / small.shape[1])
    cap.release()
    single = [x for x in xs if x is not None]
    if n and hits / n >= 0.5 and single and len(single) >= 0.7 * len(xs):
        single.sort()
        med = single[len(single) // 2]
        spread = single[int(len(single) * 0.9) - 1] - single[int(len(single) * 0.1)] if len(single) > 4 else 0
        if spread < 0.18:
            return 'crop', med
    return 'pad', None


def ass_time(t):
    t = max(t, 0)
    return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)


def esc(s):
    return s.replace('\\', '').replace('{', '').replace('}', '')


def captions_ass(words, hook, path, cap_y):
    """words: [[w, s, e], ...] relative to clip start. Chunks of up to 3 words, current word in yellow."""
    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % W, "PlayResY: %d" % H, "WrapStyle: 2", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
             "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
             "MarginR, MarginV, Encoding",
             "Style: Cap,%s,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1" % FONT,
             "Style: Hook,Anton,124,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,8,4,5,50,50,0,1",
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    chunks, cur = [], []
    for w in words:
        if not w[0]:
            continue
        cur.append(w)
        if len(cur) == 3 or w[0][-1:] in '.?!,' or (len(cur) > 1 and w[1] - cur[-2][2] > 0.6):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    for ci, ch in enumerate(chunks):
        end_of_chunk = chunks[ci + 1][0][1] if ci + 1 < len(chunks) else ch[-1][2] + 0.3
        end_of_chunk = min(end_of_chunk, ch[-1][2] + 0.8)
        for wi, w in enumerate(ch):
            s = w[1]
            e = ch[wi + 1][1] if wi + 1 < len(ch) else end_of_chunk
            if e <= s:
                continue
            txt = ' '.join(('{\\c&H00E5FF&}%s{\\c&HFFFFFF&}' % esc(x[0].upper())) if j == wi else esc(x[0].upper())
                           for j, x in enumerate(ch))
            lines.append("Dialogue: 0,%s,%s,Cap,,0,0,0,,{\\pos(%d,%d)}%s" % (ass_time(s), ass_time(e), W // 2, cap_y, txt))
    if hook:
        ws, hl, cur_l = hook.split(), [], ''
        for w in ws:
            if len(cur_l) + len(w) + 1 > 22 and cur_l:
                hl.append(cur_l)
                cur_l = w
            else:
                cur_l = (cur_l + ' ' + w).strip()
        hl.append(cur_l)
        hot = lambda w: 'TOGI' in w.upper() or any(c.isdigit() or c == '$' for c in w)
        txt = '\\N'.join(' '.join(('{\\c&H00D6FF&}%s{\\c&HFFFFFF&}' % esc(w.upper())) if hot(w) else esc(w.upper())
                                for w in l.split()) for l in hl[:3])
        # title stays on for the whole clip (how TOGI's own page and the top clip pages do it)
        lines.append("Dialogue: 1,%s,%s,Hook,,0,0,0,,{\\pos(%d,%d)}%s" % (ass_time(0), ass_time(HOOK_SECONDS), W // 2, 300, txt))
    open(path, 'w').write('\n'.join(lines) + '\n')


HOOK_SECONDS = 600
SPEED = 1.04          # slight speed-up: tighter pacing, and the clip is not a 1:1 copy of the source
ZOOM = 0.10           # slow push-in over the clip
INTRO = 0.45          # seconds of the cover frame at the start (hook + TOGI's face in frame 1)


def render(src, words, hook, dst, cover=None):
    vw, vh, dur = probe(src)
    mode, fx = face_layout(src, dur)
    tmp = tempfile.mkdtemp()
    ass = os.path.join(tmp, 'c.ass')
    if mode == 'crop':
        cw = int(vh * 9 / 16) // 2 * 2
        x = int(min(max(fx * vw - cw / 2, 0), vw - cw))
        vf = "crop=%d:%d:%d:0,scale=%d:%d,setsar=1" % (cw, vh, x, W, H)
        cap_y = int(H * 0.70)
    else:
        # full frame in the middle over a blurred, darkened copy of itself
        vf = ("split[a][b];[a]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,boxblur=30:3,eq=brightness=-0.18[bg];"
              "[b]scale=%d:-2[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1" % (W, H, W, H, W))
        cap_y = int(H * 0.72)
    words = [[w, round(s / SPEED, 2), round(e / SPEED, 2)] for w, s, e in words]
    captions_ass(words, hook, ass, cap_y)
    d = dur / SPEED
    fonts = os.path.join(ROOT, 'assets')
    vf += (",setpts=PTS/%.3f,scale=w='%d*(1+%.3f*t/%.2f)':h=-2:eval=frame,crop=%d:%d,"
           "eq=contrast=1.07:saturation=1.18,unsharp=5:5:0.6,subtitles='%s':fontsdir='%s',format=yuv420p,fps=30"
           % (SPEED, W, ZOOM, d, W, H, ass, fonts))
    body = os.path.join(tmp, 'body.mp4') if cover else dst
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex',
                    '[0:v]' + vf + '[v];[0:a]atempo=%.3f[a]' % SPEED, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-r', '30',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', body], check=True)
    if cover:
        # open on the cover (TOGI's face + the hook) for a split second, then straight into the clip
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(INTRO), '-i', cover, '-i', body,
                        '-filter_complex',
                        '[0:v]scale=%d:%d,setsar=1,fps=30,format=yuv420p[c];[1:v]setsar=1[b];'
                        'anullsrc=r=44100:cl=stereo,atrim=0:%s[s];[c][s][b][1:a]concat=n=2:v=1:a=1[v][a]' % (W, H, INTRO),
                        '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                        '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', dst], check=True)
    return mode


def words_between(tr, start, end):
    out = []
    for s in tr['segments']:
        if s['e'] < start or s['s'] > end:
            continue
        for w, ws, we in s.get('words', []):
            if ws >= start - 0.05 and we <= end + 0.05:
                out.append([w, round(ws - start, 2), round(we - start, 2)])
    return out


def transcribe(audio, meta_path, model='base.en'):
    from faster_whisper import WhisperModel
    meta = load(meta_path, {}) or {}
    vid = meta.get('id') or os.path.basename(audio).split('.')[0]
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, 'a.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', audio, '-t', str(150 * 60), '-ac', '1', '-ar', '16000', wav], check=True)
    m = WhisperModel(model, device='cpu', compute_type='int8')
    segs, _ = m.transcribe(wav, vad_filter=True, word_timestamps=True)
    out = [{'s': round(x.start, 2), 'e': round(x.end, 2), 'text': x.text.strip(),
            'words': [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for w in (x.words or [])]} for x in segs]
    os.makedirs(os.path.join(ROOT, 'transcripts'), exist_ok=True)
    dst = os.path.join(ROOT, 'transcripts', vid + '.json')
    json.dump(dict(meta, id=vid, segments=out), open(dst, 'w'))
    # a plain-text version with timestamps every segment, for picking moments
    with open(os.path.join(ROOT, 'transcripts', vid + '.txt'), 'w') as f:
        for x in out:
            f.write('[%d:%02d:%02d] %s\n' % (x['s'] // 3600, x['s'] % 3600 // 60, x['s'] % 60, x['text']))
    print('transcribed', vid, len(out), 'segments ->', dst)


def index():
    """togi/picks/index.json: every pick not rendered yet (the Windows downloader reads it)."""
    items = []
    for pf in sorted(glob.glob(os.path.join(ROOT, 'picks', '*.json'))):
        vid = os.path.basename(pf)[:-5]
        if vid == 'index':
            continue
        for p in load(pf, []):
            if p.get('skip') or os.path.exists(os.path.join(ROOT, 'out', '%s_%d.mp4' % (vid, p['n']))):
                continue
            items.append({'video': vid, 'n': p['n'], 'start': p['start'], 'end': p['end']})
    json.dump(items, open(os.path.join(ROOT, 'picks', 'index.json'), 'w'), indent=1)
    print('index:', len(items), 'pending picks')


def render_section(section, vid, n):
    tr = load(os.path.join(ROOT, 'transcripts', vid + '.json'))
    p = next(x for x in load(os.path.join(ROOT, 'picks', vid + '.json'), []) if x['n'] == n)
    out = os.path.join(ROOT, 'out', '%s_%d.mp4' % (vid, n))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cover = out[:-4] + '_cover.jpg'
    if not os.path.exists(cover):
        try:
            sys.path.insert(0, ROOT)
            import cover as cv
            cv.make(section, p.get('hook', ''), cover)
        except Exception as e:  # cover is a bonus; the clip still renders
            print('cover failed:', e)
    mode = render(section, words_between(tr, p['start'], p['end']), p.get('hook', ''), out,
                  cover if os.path.exists(cover) else None)
    json.dump(dict(p, video=vid, title=tr.get('title'), source=tr.get('url'), layout=mode,
                   file='togi/out/' + os.path.basename(out)), open(out[:-4] + '.json', 'w'), indent=1)
    print('rendered', out, mode)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    t = sp.add_parser('transcribe'); t.add_argument('audio'); t.add_argument('meta'); t.add_argument('--model', default='base.en')
    sp.add_parser('index')
    r = sp.add_parser('render'); r.add_argument('section'); r.add_argument('video'); r.add_argument('n', type=int)
    a = ap.parse_args()
    if a.cmd == 'transcribe':
        transcribe(a.audio, a.meta, a.model)
    elif a.cmd == 'index':
        index()
    else:
        render_section(a.section, a.video, a.n)
