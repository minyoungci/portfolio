"""Turn the rendered frames into the web opening.

1. Blends the true page image (the 1920x1080 screenshot that was also the monitor texture) over
   the screen in the last part of the push-in, warped onto the panel's projected corners. The
   final frame is then the page pixel for pixel, so the overlay can fade onto the real page.
2. Encodes intro/enter as H.264 MP4 at 1920 and 1280 wide, plus the two stills the page shows
   before the video starts (first.jpg) and while it waits (idle.jpg).

    python3 encode.py --frames <dir with intro/ and enter/> --corners calib/corners.json \
        --screen tex/screen_home.png --out <site>/public/opening
"""
import argparse, json, os, subprocess, tempfile
import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('--frames', required=True)
ap.add_argument('--corners', required=True)
ap.add_argument('--screen', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--blend-from', type=float, default=0.55, help='enter-clip time (0-1) where the page image starts to take over')
A = ap.parse_args()

ENTER = (101, 142)
corners = json.load(open(A.corners))['frames']
page = cv2.imread(A.screen, cv2.IMREAD_COLOR)
PH, PW = page.shape[:2]
src = np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]])
ones = np.full((PH, PW), 255, np.uint8)


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def read(path):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit(f'missing frame {path}')
    return im


with tempfile.TemporaryDirectory() as tmp:
    enter_dir = os.path.join(tmp, 'enter')
    os.makedirs(enter_dir)
    for i, f in enumerate(range(ENTER[0], ENTER[1] + 1)):
        frame = read(os.path.join(A.frames, 'enter', f'f_{f:04d}.png'))
        H, W = frame.shape[:2]
        t = (f - ENTER[0]) / (ENTER[1] - ENTER[0])
        w = smoothstep(A.blend_from, 1.0, t)
        if w > 0:
            dst = np.float32(corners[str(f)]) * np.float32([W / 1920, H / 1080])
            M = cv2.getPerspectiveTransform(src, dst)
            warped = cv2.warpPerspective(page, M, (W, H), flags=cv2.INTER_AREA if t < 0.9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            mask = cv2.warpPerspective(ones, M, (W, H), flags=cv2.INTER_LINEAR)
            alpha = (mask.astype(np.float32) / 255.0 * w)[..., None]
            frame = (frame.astype(np.float32) * (1 - alpha) + warped.astype(np.float32) * alpha + 0.5).astype(np.uint8)
        if f == ENTER[1]:
            frame = page.copy() if page.shape == frame.shape else cv2.resize(page, (W, H), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(enter_dir, f'f_{i:04d}.png'), frame, [cv2.IMWRITE_PNG_COMPRESSION, 1])

    os.makedirs(A.out, exist_ok=True)
    intro = os.path.join(A.frames, 'intro', 'f_%04d.png')
    enter = os.path.join(enter_dir, 'f_%04d.png')

    def enc(pattern, start, out, width, crf):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        vf = f'scale={width}:-2:flags=lanczos,format=yuv420p'
        cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-start_number', str(start), '-i', pattern,
               '-vf', vf, '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-tune', 'film',
               '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', out]
        subprocess.run(cmd, check=True)
        print(out, os.path.getsize(out) // 1024, 'KB')

    for width, crf in ((1920, 19), (1280, 21)):
        enc(intro, 1, os.path.join(A.out, str(width), 'intro.mp4'), width, crf)
        enc(enter, 0, os.path.join(A.out, str(width), 'enter.mp4'), width, crf)

    first = read(os.path.join(A.frames, 'intro', 'f_0001.png'))
    idle = read(os.path.join(A.frames, 'intro', 'f_0072.png'))
    cv2.imwrite(os.path.join(A.out, 'first.jpg'), first, [cv2.IMWRITE_JPEG_QUALITY, 84, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
    cv2.imwrite(os.path.join(A.out, 'idle.jpg'), idle, [cv2.IMWRITE_JPEG_QUALITY, 84, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
    for n in ('first.jpg', 'idle.jpg'):
        print(n, os.path.getsize(os.path.join(A.out, n)) // 1024, 'KB')
