"""Drive one Service Studio window in the background: the real pointer, keyboard and focus are never used.

  ss_bg.py windows                              list the Service Studio windows and dialogs (handle, title, place)
  ss_bg.py shot  --window H <file.png>          picture of the window or dialog, also when another window covers it
  ss_bg.py click --window H X Y                 one click; X Y are pixels in the picture made by `shot`
  ss_bg.py type  --window H X Y "text"          click the field, then type; --clear removes the old text first
  ss_bg.py close --window H                     close a dialog without applying it (refuses main windows)
  ss_bg.py tabs  --window H [index]             list the module tabs of a main window, or select one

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
    u.EnumWindows(CB(lambda h, _: (u.IsWindowVisible(h) and title(h) and is_studio(h) and out.append(h)) or True), 0)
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
    a = rect(h); sx, sy = a[0] + x, a[1] + y; found = []
    def cb(c, _):
        r = rect(c)
        if u.IsWindowVisible(c) and cls(c) == "Chrome_RenderWidgetHostHWND" and r[0] <= sx < r[2] and r[1] <= sy < r[3]: found.append((c, r))
        return True
    u.EnumChildWindows(h, CB(cb), 0)
    if len(found) != 1: stop("%d pages under this point: use windows-mcp for this control" % len(found))
    c, r = found[0]
    return c, ((sy - r[1]) << 16) | (sx - r[0])


def click(h, x, y):
    if not u.IsWindowEnabled(h) or any(u.GetWindow(x, 4) == h for x in windows()): stop("a dialog is open on top of this window: use the dialog's handle")
    c, p = view(h, x, y)
    for msg, w in ((0x200, 0), (0x201, 1), (0x202, 0)): u.PostMessageW(c, msg, w, p); time.sleep(.1)
    return c


def shot(h, path):
    from PIL import Image
    l, t, r, b = rect(h); w, d = r - l, b - t; dc = u.GetWindowDC(h); m = g.CreateCompatibleDC(dc); bm = g.CreateCompatibleBitmap(dc, w, d); old = g.SelectObject(m, bm)
    u.PrintWindow(h, m, 2); head = (C.c_uint32 * 10)(40, w, (-d) & 0xFFFFFFFF, 1 | 32 << 16); buf = C.create_string_buffer(w * d * 4)
    g.SelectObject(m, old); g.GetDIBits(m, bm, 0, d, buf, head, 0); g.DeleteObject(bm); g.DeleteDC(m); u.ReleaseDC(h, dc)
    im = Image.frombuffer("RGB", (w, d), buf, "raw", "BGRX", 0, 1)
    if im.getextrema() == ((0, 0),) * 3: stop("the picture is empty")
    im.save(path); print("%s %dx%d" % (path, w, d))


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == "windows":
        for h in windows(): print(h, "dialog of %d" % u.GetWindow(h, 4) if u.GetWindow(h, 4) else "main", ascii(title(h)), rect(h), "minimised" if u.IsIconic(h) else "")
        return
    if cmd not in ("shot", "click", "type", "close", "tabs"): sys.exit(__doc__)
    h = pick(a)
    if cmd == "shot": shot(h, a[0])
    elif cmd == "click": click(h, int(a[0]), int(a[1])); print("sent")
    elif cmd == "type":
        clear = "--clear" in a; a = [x for x in a if x != "--clear"]; c = click(h, int(a[0]), int(a[1])); time.sleep(.4)
        if clear:
            for vk in [0x23] + [0x08] * 80: u.PostMessageW(c, 0x100, vk, 1); u.PostMessageW(c, 0x101, vk, 0xC0000001 - (1 << 32))
            time.sleep(.5)
        for ch in a[2]: u.PostMessageW(c, 0x102, ord(ch), 1); time.sleep(.04)
        print("sent")
    elif cmd == "close":
        if not u.GetWindow(h, 4): stop("this is a main window, not a dialog")
        u.PostMessageW(h, 0x10, 0, 0); print("sent")
    else:
        ps = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ss_tabs.ps1")
        sys.exit(subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps, str(h)] + a[:1]).returncode)


if __name__ == "__main__": main()
