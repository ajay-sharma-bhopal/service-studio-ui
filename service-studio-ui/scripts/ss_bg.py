"""Drive one Service Studio window in the background: the real pointer, keyboard and focus are never used.

  ss_bg.py windows                              list the Service Studio windows and dialogs (handle, title, place)
  ss_bg.py shot  --window H <file.png>          picture of the window or dialog, also when another window covers it
  ss_bg.py click --window H X Y                 one click; X Y are pixels in the picture made by `shot`
  ss_bg.py type  --window H X Y "text"          click the field, then type; --clear removes the old text first
  ss_bg.py close --window H                     close a dialog without applying it (refuses main windows)
  ss_bg.py deps  --window D --producer P --out file.png Element ...
                                                in an open Manage Dependencies dialog: choose the producer, find and tick each element,
                                                and put a picture of every result in one file. Never clicks Apply. --row N chooses the
                                                N-th module when the name matches several
  ss_bg.py tabs  --window H [index]             list the module tabs of a main window with their names, or select one
  ss_bg.py closetab --window H <module name>    close the tab with exactly this name. With unsaved changes Service Studio asks first: look at `windows`

Works on Service Studio only: every handle is checked. With one main window --window may be left out; with more it is required.
Needs Windows and Pillow. A minimised window can't be used."""
import ctypes as C, os, subprocess, sys, time
from ctypes import wintypes as W

u = C.WinDLL("user32", use_last_error=True); k = C.WinDLL("kernel32"); g = C.WinDLL("gdi32")
u.SetProcessDpiAwarenessContext(C.c_void_p(-4))
for f, a, r in ((u.PostMessageW, [W.HWND, W.UINT, W.WPARAM, W.LPARAM], W.BOOL), (u.GetWindow, [W.HWND, W.UINT], W.HWND), (u.GetWindowDC, [W.HWND], W.HDC),
                (g.CreateCompatibleDC, [W.HDC], W.HDC), (g.CreateCompatibleBitmap, [W.HDC, C.c_int, C.c_int], W.HBITMAP), (g.SelectObject, [W.HDC, W.HGDIOBJ], W.HGDIOBJ),
                (u.PrintWindow, [W.HWND, W.HDC, W.UINT], W.BOOL), (g.GetDIBits, [W.HDC, W.HBITMAP, W.UINT, W.UINT, C.c_void_p, C.c_void_p, W.UINT], C.c_int),
                (k.OpenProcess, [W.DWORD, W.BOOL, W.DWORD], W.HANDLE), (k.QueryFullProcessImageNameW, [W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD)], W.BOOL),
                (k.CloseHandle, [W.HANDLE], W.BOOL), (g.DeleteObject, [W.HGDIOBJ], W.BOOL), (g.DeleteDC, [W.HDC], W.BOOL), (u.ReleaseDC, [W.HWND, W.HDC], C.c_int)):
    f.argtypes, f.restype = a, r
CB = C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)


def stop(t): sys.exit("STOP: " + t)
def title(h): b = C.create_unicode_buffer(300); u.GetWindowTextW(h, b, 300); return b.value
def cls(h): b = C.create_unicode_buffer(100); u.GetClassNameW(h, b, 100); return b.value
def rect(h): r = W.RECT(); u.GetWindowRect(h, C.byref(r)); return r.left, r.top, r.right, r.bottom


def is_studio(h):
    p = W.DWORD(); u.GetWindowThreadProcessId(h, C.byref(p)); x = k.OpenProcess(0x1000, False, p.value)
    if not x: return False
    b = C.create_unicode_buffer(500); n = W.DWORD(500); ok = k.QueryFullProcessImageNameW(x, 0, b, C.byref(n)); k.CloseHandle(x)
    return bool(ok) and "servicestudio" in b.value.split("\\")[-1].replace(" ", "").lower()


def windows():
    out = []
    u.EnumWindows(CB(lambda h, _: (u.IsWindowVisible(h) and (title(h) or u.GetWindow(h, 4)) and is_studio(h) and out.append(h)) or True), 0)
    return out


def pick(args):
    all_ = windows()
    if "--window" in args:
        i = args.index("--window"); h = int(args[i + 1]); del args[i:i + 2]
        if h not in all_: stop("%d is not a Service Studio window, run `windows` again" % h)
    else:
        main = [x for x in all_ if not u.GetWindow(x, 4)]
        if len(main) != 1: stop("%d Service Studio windows are open: choose one with --window" % len(main))
        h = main[0]
    if u.IsIconic(h): stop("the window is minimised")
    return h


def view(h, x, y):
    """The embedded page under a point of the picture, and the point inside it."""
    a = rect(h); sx, sy = a[0] + x, a[1] + y
    found = []
    def cb(c, _):
        r = rect(c)
        if u.IsWindowVisible(c) and cls(c) == "Chrome_RenderWidgetHostHWND" and r[0] <= sx < r[2] and r[1] <= sy < r[3]: found.append((c, r))
        return True
    u.EnumChildWindows(h, CB(cb), 0)
    if not found: stop("no page under this point. While the PC is locked, Service Studio takes no clicks and pictures stay old: wait until it is unlocked")
    if len(found) != 1: stop("%d pages under this point: use windows-mcp for this control" % len(found))
    c, r = found[0]
    return c, ((sy - r[1]) << 16) | (sx - r[0])


SCALE = 1   # deps sets it when the dialog is drawn larger (screen scale 150 %): pictures are made smaller, clicks go to the larger place


def click(h, x, y):
    x, y = round(x * SCALE), round(y * SCALE)
    if not u.IsWindowEnabled(h) or any(u.GetWindow(x, 4) == h and (title(x) or rect(x)[3] - rect(x)[1] > 130) for x in windows()): stop("a dialog is open on top of this window: use the dialog's handle")
    c, p = view(h, x, y)
    for msg, w in ((0x200, 0), (0x201, 1), (0x202, 0)): u.PostMessageW(c, msg, w, p); time.sleep(.1)
    return c


def grab(h):
    from PIL import Image
    l, t, r, b = rect(h); w, d = r - l, b - t; dc = u.GetWindowDC(h); m = g.CreateCompatibleDC(dc); bm = g.CreateCompatibleBitmap(dc, w, d); old = g.SelectObject(m, bm)
    u.PrintWindow(h, m, 2); head = (C.c_uint32 * 10)(40, w, (-d) & 0xFFFFFFFF, 1 | 32 << 16); buf = C.create_string_buffer(w * d * 4)
    g.SelectObject(m, old); g.GetDIBits(m, bm, 0, d, buf, head, 0); g.DeleteObject(bm); g.DeleteDC(m); u.ReleaseDC(h, dc)
    im = Image.frombuffer("RGB", (w, d), buf, "raw", "BGRX", 0, 1)
    if im.getextrema() == ((0, 0),) * 3: stop("the picture is empty")
    return im if SCALE == 1 else im.resize((round(w / SCALE), round(d / SCALE)), Image.BILINEAR)


def shot(h, path): im = grab(h); im.save(path); print("%s %dx%d" % (path, im.width, im.height))


def write(h, x, y, text, clear):
    c = click(h, x, y); time.sleep(.4)
    if clear:
        for vk in [0x23] + [0x08] * 80: u.PostMessageW(c, 0x100, vk, 1); u.PostMessageW(c, 0x101, vk, 0xC0000001 - (1 << 32))
        time.sleep(.5)
    for ch in text: u.PostMessageW(c, 0x102, ord(ch), 1); time.sleep(.04)


# ---- Manage Dependencies: places in the 826 x 660 picture of the dialog (Service Studio 11.55)
LEFT, RIGHT = (20, 139, 322, 489), (352, 139, 806, 489)


def settled(h, box, least, most, filled=True):
    """Waits until a list stopped changing (and shows something); returns the whole picture."""
    end, start, last = time.time() + most, time.time(), None
    while time.time() < end:
        im = grab(h); now = im.crop(box)
        empty = all(a == b for a, b in now.getextrema())
        if last is not None and now.tobytes() == last and time.time() - start > least and not (filled and empty): return im
        last = now.tobytes(); time.sleep(.6)
    return None


def box_state(im, x, y):
    """A tick box at this place: empty, ticked, partly or None."""
    inner = [im.getpixel((a, b)) for a in range(x - 5, x + 6) for b in range(y - 5, y + 6)]
    white = sum(min(p) > 248 for p in inner); blue = sum(p[2] > 235 and p[0] < 160 for p in inner)
    if white > 100: return "empty"
    if white + blue < 70 or blue < 30: return None
    return "partly" if all(min(im.getpixel((x + d, y))) > 225 for d in (-2, 0, 2)) else "ticked"


DY = 0   # a library module has a second line under the title, so its lists sit 12 px lower


def leaf(im, first=False):
    """The one element the search left: (x, y, state), or a reason why it is not exactly one."""
    n = 0
    while n < 8 and box_state(im, 365 + 20 * n, 156 + DY + 20 * n): n += 1
    if n < 2: return "nothing found"
    y = 156 + DY + 20 * n
    if not first and any(lo != hi for lo, hi in im.crop((356, y - 8, 800, y + 8)).getextrema()): return "more than one row matches: look at the picture, and when yours is the top one give its name as NAME:first"
    return 365 + 20 * (n - 1), y - 20, box_state(im, 365 + 20 * (n - 1), y - 20)


def deps(h, a):
    global DY, LEFT, RIGHT, SCALE
    from PIL import Image
    def opt(n, d=None):
        if n not in a: return d
        i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    producer, out, row = opt("--producer"), opt("--out"), opt("--row")
    if not producer or not out or not a: sys.exit(__doc__)
    if title(h) != "Manage Dependencies": stop("this is not the Manage Dependencies dialog")
    l, t, r, b = rect(h); SCALE = (r - l) / 826
    if abs((b - t) / SCALE - 660) > 3: SCALE = 1
    im = settled(h, LEFT, 0, 90)
    if im is None: stop("the module list did not load in 90 s")
    if any(lo != hi for lo, hi in im.crop((20, 72, 380, 82)).getextrema()): DY, LEFT, RIGHT = 12, (20, 151, 322, 489), (352, 151, 806, 489)
    if im.size != (826, 660): stop("the dialog is %dx%d, the places are known for 826x660: use shot and click" % im.size)
    click(h, 260, 105 + DY); time.sleep(1)  # All: the dialog remembers "In use" from the last time, and then a new producer is not in the list
    write(h, 130, 105 + DY, producer, True); im = settled(h, LEFT, 2.5, 15); rows = 0
    # Modules are dark text; the last row is a blue link to Forge.
    while im and rows < 19 and any(max(im.getpixel((x, y))) < 110 for x in range(23, 200) for y in range(141 + DY + 18 * rows, 155 + DY + 18 * rows)): rows += 1
    if not rows: stop("no module matches " + producer)
    if rows > 1 and not row: stop("%d modules match %s: look at a picture and add --row N" % (rows, producer))
    click(h, 90, 147 + DY + 18 * (int(row or 1) - 1)); time.sleep(1); pics, bad = [], 0
    if settled(h, RIGHT, 2, 40) is None: stop("the elements of the producer did not load in 40 s")
    for name in a:
        first = name.endswith(":first"); name = name[:-6] if first else name  # File_Get:first when File_GetBinary matches too
        write(h, 460, 105 + DY, name, True); im = settled(h, RIGHT, 2.5, 15, False); time.sleep(1.2); im = im and grab(h); f = leaf(im, first) if im else "the list did not settle"
        if isinstance(f, str): say = "NOT TICKED: " + f
        elif f[2] != "empty": say = "left alone, already " + f[2]
        else:
            click(h, f[0], f[1]); time.sleep(1.2); im = grab(h); now = box_state(im, f[0], f[1]); say = "ticked" if now == "ticked" else "NOT TICKED: the box shows %s" % now
        bad += say.startswith("NOT"); print("%s: %s" % (name, say)); pics.append((im or grab(h)).crop((0, 80, 826, 300)))
    sheet = Image.new("RGB", (826, 220 * len(pics)))
    for i, x in enumerate(pics): sheet.paste(x, (0, 220 * i))
    sheet.save(out); print("%s: read every name in it, then click Apply (%d,%d) or Cancel (%d,%d)" % (out, 575 * SCALE, 626 * SCALE, 768 * SCALE, 626 * SCALE)); sys.exit(1 if bad else 0)


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == "windows":
        for h in windows(): print(h, "dialog of %d" % u.GetWindow(h, 4) if u.GetWindow(h, 4) else "main", ascii(title(h)), rect(h), "minimised" if u.IsIconic(h) else "")
        return
    if cmd not in ("shot", "click", "type", "close", "tabs", "closetab", "deps"): sys.exit(__doc__)
    h = pick(a)
    if cmd == "shot": shot(h, a[0])
    elif cmd == "click": click(h, int(a[0]), int(a[1])); print("sent")
    elif cmd == "type":
        clear = "--clear" in a; a = [x for x in a if x != "--clear"]; write(h, int(a[0]), int(a[1]), a[2], clear)
        print("sent")
    elif cmd == "deps": deps(h, a)
    elif cmd == "close":
        if not u.GetWindow(h, 4): stop("this is a main window, not a dialog")
        u.PostMessageW(h, 0x10, 0, 0); print("sent")
    else:
        ps = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ss_tabs.ps1")
        sys.exit(subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps, str(h)] + (["-Close", a[0]] if cmd == "closetab" else a[:1])).returncode)


if __name__ == "__main__": main()
