"""EtherCAT StarterKit (AN-229) 操作パネル

LANポートを選ぶ → スキャン → 見つかった機器を選ぶ → 操作画面、の順に進みます。
LEDとブザーをクリックで動かし、スイッチの状態を表示する説明用の簡易マスターです。
EtherCATの状態（INIT、PRE-OP、SAFE-OP、OP）も切り替えられます。
必要なもの: Windows、Npcap、pysoem
"""
import ctypes
import json
import os
import queue
import struct
import sys
import threading
import time
import tkinter as tk
import winreg
from tkinter import ttk

try:
    import pysoem
    IMPORT_ERROR = None
except Exception as e:                      # Npcapが無いとここで失敗する
    pysoem = None
    IMPORT_ERROR = e

VENDOR = 0x0A68
PRODUCTS = (0x0102, 0x0103)
CYCLE = 0.010                               # 通信周期（秒）
INPUT_WAIT = 1.0                            # OPにしてから、基板がスイッチの値を出し始めるまで（秒）
LOST_CYCLES = 20                            # 続けて失敗したら切断とみなす回数
INIT, PREOP, SAFEOP, OP = 1, 2, 4, 8
STATES = {                                  # 状態: (名前, RUN LEDの光り方, 説明)
    INIT: ("INIT", "消灯", "起動直後。データは流れません"),
    PREOP: ("PRE-OP", "点滅", "準備中。データは流れません"),
    SAFEOP: ("SAFE-OP", "1回ずつ点滅", "運転の手前。値はまだ動きません"),
    OP: ("OP", "点灯", "運転中。入力も出力も動きます"),
}
CONFIG = os.path.join(os.environ.get("APPDATA", "."), "StarterKitPanel", "config.json")


def windows_adapters():
    """{GUID: (「イーサネット 3」などの名前, ケーブルがつながっているか)}"""
    size = ctypes.c_ulong(65536)
    buf = ctypes.create_string_buffer(size.value)
    get = ctypes.windll.iphlpapi.GetAdaptersAddresses
    if get(0, 0x2E, None, buf, ctypes.byref(size)):         # 0x2E: IPアドレスなどは省く
        return {}
    out, p = {}, ctypes.addressof(buf)
    while p:                                                # IP_ADAPTER_ADDRESSES（64bit）
        guid = ctypes.string_at(ctypes.c_void_p.from_address(p + 16).value).decode()
        name = ctypes.wstring_at(ctypes.c_void_p.from_address(p + 72).value)
        out[guid.upper()] = (name, ctypes.c_uint32.from_address(p + 104).value == 1)
        p = ctypes.c_void_p.from_address(p + 8).value
    return out


def registry_name(guid):
    """使われていないLANポートは上の一覧に出ないので、登録名を調べる"""
    key = (r"SYSTEM\CurrentControlSet\Control\Network"
           r"\{4D36E972-E325-11CE-BFC1-08002BE10318}" + f"\\{guid}\\Connection")
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as k:
            return winreg.QueryValueEx(k, "Name")[0]
    except OSError:
        return "LANポート"


def adapters():
    """[(内部名, 名前, 種類, 接続中か)] 有線LANらしいものだけを返す"""
    skip = ("miniport", "loopback", "wi-fi", "wireless", "bluetooth", "hyper-v", "virtual")
    names = windows_adapters()
    out = []
    for a in pysoem.find_adapters():
        d = a.desc.decode("mbcs", "replace") if isinstance(a.desc, bytes) else a.desc
        if not any(s in d.lower() for s in skip):
            guid = a.name.split("NPF_")[-1]
            name, up = names.get(guid.upper()) or (registry_name(guid), False)
            out.append((a.name, name, d, up))
    return out


class Pcap:
    """Npcapで、1つのLANポートに生のパケットを送受信する"""
    dll = None

    def __init__(self, port):
        if Pcap.dll is None:
            folder = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32")
            path = os.path.join(folder, "Npcap", "wpcap.dll")
            if not os.path.exists(path):
                path = os.path.join(folder, "wpcap.dll")
            d = ctypes.WinDLL(path, winmode=0x8)            # 同じフォルダーのPacket.dllも使う
            v, i = ctypes.c_void_p, ctypes.c_int
            d.pcap_open_live.restype = v
            d.pcap_open_live.argtypes = [ctypes.c_char_p, i, i, i, ctypes.c_char_p]
            d.pcap_sendpacket.argtypes = [v, ctypes.c_char_p, i]
            d.pcap_next_ex.argtypes = [v, ctypes.POINTER(v), ctypes.POINTER(v)]
            d.pcap_setmintocopy.argtypes = [v, i]
            d.pcap_close.argtypes = [v]
            Pcap.dll = d
        self.h = self.dll.pcap_open_live(port.encode(), 65536, 1, 1, ctypes.create_string_buffer(256))
        if not self.h:
            raise OSError("LANポートを開けませんでした")
        self.dll.pcap_setmintocopy(self.h, 0)               # 届いたらすぐ受け取る

    def send(self, data):
        return self.dll.pcap_sendpacket(self.h, data, len(data)) == 0

    def receive(self):
        head, data = ctypes.c_void_p(), ctypes.c_void_p()
        if self.dll.pcap_next_ex(self.h, ctypes.byref(head), ctypes.byref(data)) != 1:
            return b""
        size = ctypes.c_uint32.from_address(head.value + 8).value
        return ctypes.string_at(data.value, size)

    def close(self):
        self.dll.pcap_close(self.h)


def count_slaves(port, tries=3):
    """EtherCAT機器の台数を調べる。読み取りだけなので、機器の状態は変わらない

    全機器あての読み取り（BRD）を1つ送る。機器は通過するパケットの末尾の数（WKC）を
    1ずつ増やして返すので、返ってきたWKCが台数になる。
    """
    INDEX = 0xE5                                            # pysoemが使わない番号
    datagram = struct.pack("<BBHHHH", 7, INDEX, 0, 0x0000, 2, 0) + bytes(2) + bytes(2)
    frame = (b"\xff" * 6 + b"\x02\x00\x00\x00\x00\x01" + b"\x88\xa4"
             + struct.pack("<H", len(datagram) | 0x1000) + datagram).ljust(60, b"\0")
    p = Pcap(port)
    try:
        for _ in range(tries):
            p.send(frame)
            limit = time.perf_counter() + 0.05
            while time.perf_counter() < limit:
                d = p.receive()
                # 自分が送ったパケットも見えるが、そのWKCは0
                if len(d) >= 30 and d[12:14] == b"\x88\xa4" and d[16:18] == bytes((7, INDEX)):
                    wkc = struct.unpack_from("<H", d, 28)[0]
                    if wkc:
                        return wkc
        return 0
    finally:
        p.close()


class Probe(threading.Thread):
    """ケーブルのつながったLANポートに、EtherCAT機器がいるかを調べる"""

    def __init__(self, ports):
        super().__init__(daemon=True)
        self.ports = ports
        self.result = {}                    # {内部名: 台数}

    def run(self):
        for port in self.ports:
            try:
                self.result[port] = count_slaves(port)
            except Exception:
                self.result[port] = 0


def is_starterkit(vendor, product):
    return vendor == VENDOR and product in PRODUCTS


def reset_and_close(m):
    try:
        m.state = pysoem.INIT_STATE
        m.write_state()
    finally:
        m.close()


class Scan(threading.Thread):
    """選んだLANポートにつながっている機器を調べる"""

    def __init__(self, port):
        super().__init__(daemon=True)
        self.port = port
        self.devices = []                   # [(機器名, ベンダーID, 製品コード, リビジョン)]
        self.error = None

    def run(self):
        m = pysoem.Master()
        m.always_release_gil = True
        try:
            m.open(self.port)
        except Exception:
            self.error = "LANポートを開けませんでした"
            return
        try:
            if m.config_init() > 0:
                self.devices = [(s.name, s.man, s.id, s.rev) for s in m.slaves]
        except Exception as e:
            self.error = f"スキャンできませんでした: {e}"
        finally:
            reset_and_close(m)


class Link(threading.Thread):
    """EtherCAT通信。pysoemの呼び出しは、すべてこのスレッドで行う"""

    def __init__(self, port, index=0):
        super().__init__(daemon=True)
        self.port = port
        self.index = index                  # 操作する機器の番号（0から）
        self.led = 0
        self.buzzer = 0
        self.push = self.toggle = None
        self.state = INIT                   # 今の状態
        self.target = INIT                  # 画面で選んだ状態
        self.events = queue.Queue()         # ("connected"|"failed"|"closed", 内容)
        self.stop = threading.Event()
        self.cycles = self.errors = 0
        self.input_from = 0                 # この時刻から、スイッチの値を画面に出す

    def run(self):
        message = None
        try:
            message = self._run()
        except Exception as e:
            message = f"通信エラー: {e}"
        self.push = self.toggle = None
        self.events.put(("closed", message))

    def _run(self):
        m = pysoem.Master()
        m.always_release_gil = True         # 通信待ちの間も画面を動かす
        try:
            m.open(self.port)
        except Exception:
            return "LANポートを開けませんでした"
        try:
            if m.config_init() <= self.index:
                return "機器が見つかりません。電源とLANケーブルを確認してください"
            if not all(is_starterkit(s.man, s.id) for s in m.slaves):
                return "StarterKit以外の機器がつながっているため、中止しました"
            return self._operate(m)
        finally:
            reset_and_close(m)

    def _exchange(self, m, led, buzzer):
        s = m.slaves[self.index]
        s.output = bytes((led & 0xFF, led >> 8 & 0xFF, buzzer & 1))
        m.send_processdata()
        return m.receive_processdata(5000)

    def _operate(self, m):
        m.config_map()
        s = m.slaves[self.index]
        if len(s.output) != 3 or len(s.input) != 2:
            return "データの構成がStarterKitと違います"
        # 準備ができたらINITに戻す。ここから先は、画面で選んだ状態へ進む
        m.state_check(pysoem.SAFEOP_STATE, 2_000_000)
        self._exchange(m, 0, 0)
        m.state = pysoem.INIT_STATE
        m.write_state()
        limit = time.perf_counter() + 2
        while m.read_state() != pysoem.INIT_STATE:
            if time.perf_counter() > limit or self.stop.is_set():
                return "機器をINITにできませんでした"
            time.sleep(CYCLE)
        self.state = INIT
        self.events.put(("connected", None))
        lost, n, grace, t = 0, 0, 0, time.perf_counter()
        while not self.stop.is_set():
            if self.target != self.state:
                self._change(m, self.target)
                lost, grace = 0, time.perf_counter() + 4        # 切り替え直後の抜けは数えない
            n += 1
            ok = True
            if self.state >= SAFEOP:        # データのやり取りはSAFE-OPから
                ok = self._data(m)
            if n % 10 == 0:                 # 機器が本当にその状態か、ときどき確かめる
                ok = self._read_state(m) and ok
            lost = 0 if ok else lost + 1
            if lost >= LOST_CYCLES and time.perf_counter() > grace:
                return "接続が切れました。電源とLANケーブルを確認してください"
            t = max(t + CYCLE, time.perf_counter())
            time.sleep(max(0, t - time.perf_counter()))
        self._all_off(m)                    # 終わる前に、すべて消す
        return None

    def _data(self, m):
        """1回分のデータをやり取りする。機器から返事があればTrue

        StarterKitがスイッチの値を更新するのはOPの間だけ。SAFE-OPで読めるのは
        前の古い値なので、画面には出さない。
        """
        on = self.state == OP
        self.cycles += 1
        wkc = self._exchange(m, self.led if on else 0, self.buzzer if on else 0)
        if on and time.perf_counter() > self.input_from:
            if wkc >= m.expected_wkc:
                self.push, self.toggle = m.slaves[self.index].input
            else:
                self.errors += 1
        return wkc > 0

    def _all_off(self, m):
        self.led = self.buzzer = 0
        if self.state >= SAFEOP:
            for _ in range(5):
                self._exchange(m, 0, 0)
                time.sleep(CYCLE)

    def _read_state(self, m):
        m.read_state()
        v = m.slaves[self.index].state
        if v & 0x0F in STATES and v & 0x0F != self.state:       # 機器側で状態が変わった
            self.state = self.target = v & 0x0F
            self.push = self.toggle = None
            self.input_from = time.perf_counter() + INPUT_WAIT
            self.led = self.buzzer = 0
        return v != 0

    def _change(self, m, target):
        """状態を切り替える。上げるときはINIT→PRE-OP→SAFE-OP→OPと1段ずつ進む"""
        if target < self.state:
            self._all_off(m)
            steps = [target]
        else:
            steps = [v for v in STATES if self.state < v <= target]
        for v in steps:
            if v < OP:
                self.push = self.toggle = None
            m.state = v
            m.write_state()
            s, limit = m.slaves[self.index], time.perf_counter() + 2
            while True:
                if v >= SAFEOP:
                    self._exchange(m, 0, 0)
                m.read_state()
                if s.state == v:
                    break
                if time.perf_counter() > limit:
                    self.events.put(("failed", f"{STATES[v][0]}に切り替えできません"))
                    self.target = self.state
                    return
                time.sleep(CYCLE)
            self.input_from = time.perf_counter() + INPUT_WAIT
            self.state = v
            hold = time.perf_counter() + (0.4 if v != target else 0)    # 途中の状態も見えるように
            while time.perf_counter() < hold and not self.stop.is_set():
                if v >= SAFEOP:
                    self._data(m)
                time.sleep(CYCLE)


# ---------------------------------------------------------------- 画面
PCB, PCB_D, SILK = "#1f7560", "#145243", "#ffffff"
CASE, LED_ON, LED_OFF = "#f07a12", "#a8f03c", "#103f34"
METAL, DARK, PALE = "#d5dbd8", "#14231e", "#cfe5dd"
FONT = "Yu Gothic UI"


class App:
    W, H = 1000, 612
    STEPS = ("1  LANポートを選ぶ", "2  機器を選ぶ", "3  操作する")

    def __init__(self, root, auto=False):
        self.root = root
        # 画面の拡大率に合わせる。はみ出すときは、入る大きさまで縮める
        self.k = min(root.winfo_fpixels("1i") / 96,
                     (root.winfo_screenheight() - 90) / (self.H + 56),
                     (root.winfo_screenwidth() - 20) / self.W)
        root.tk.call("tk", "scaling", self.k * 96 / 72)
        self.auto = auto                    # 前回のLANポートで、操作画面まで自動で進む
        self.scan = self.link = self.probe = None
        self.found = {}                     # {LANポート: EtherCAT機器の台数}
        self.next_probe = 0
        self.connected = False
        self.closing = False
        self.led = self.buzzer = 0
        self.shown = None
        self.oy = 0                         # 描く位置の縦のずらし量
        self.hint = None                    # (消す時刻, 一時的に出す説明)
        self.ports = []
        self.devices = []
        self.ticks = 0
        root.title("EtherCAT StarterKit 操作パネル")
        try:                                # exeの中、またはこのファイルと同じ場所のアイコン
            here = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
            root.iconbitmap(default=os.path.join(here, "icon.ico"))
        except tk.TclError:
            pass
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.close)
        st = ttk.Style()
        st.configure(".", font=(FONT, 11))
        st.configure("TButton", padding=self.p(6))
        st.configure("Main.TButton", font=(FONT, 12, "bold"), padding=(self.p(22), self.p(8)))
        st.configure("Treeview", font=(FONT, 12), rowheight=self.p(40))
        st.configure("Treeview.Heading", font=(FONT, 11))

        head = tk.Frame(root, bg="#ffffff")
        head.pack(fill="x")
        self.steps = []
        for i, t in enumerate(self.STEPS):
            if i:
                tk.Label(head, text="›", bg="#ffffff", fg="#6b7a75", font=(FONT, 14)).pack(side="left")
            w = tk.Label(head, text=t, bg="#ffffff", padx=self.p(14), pady=self.p(12))
            w.pack(side="left")
            self.steps.append(w)
        self.btn = ttk.Button(head, text="切断", command=self.disconnect)
        self.status = tk.Label(head, bg="#ffffff", font=(FONT, 11, "bold"))

        body = tk.Frame(root, width=self.p(self.W), height=self.p(self.H))
        body.pack()
        body.pack_propagate(False)
        self.pages = [self.page_port(body), self.page_device(body), None]
        self.c = tk.Canvas(body, bg=CASE, highlightthickness=0)
        self.pages[2] = self.c
        self.draw_board()
        self.show(0)
        if pysoem is None:
            self.say(0, "Npcapが必要です。インストールしてから、開き直してください", True)
        else:
            self.load_ports(self._saved())
            if auto and self.ptree.selection():
                self.start_scan()
        self.tick()

    # --- 画面1: LANポート
    def page_port(self, body):
        f, self.ptree, self.pmsg, foot = self.list_page(
            body, "StarterKitをつないだLANポートを選んでください",
            (("名前", 170), ("ケーブル", 120), ("EtherCAT", 150), ("種類", 490)))
        self.ptree.tag_configure("yes", foreground="#1b7a3d", font=(FONT, 12, "bold"))
        self.scan_btn = ttk.Button(foot, text="スキャン", style="Main.TButton", command=self.start_scan)
        self.scan_btn.pack(side="right")
        self.ptree.bind("<<TreeviewSelect>>", lambda e: (self.say(0, ""), self.update_buttons()))
        for ev in ("<Double-1>", "<Return>"):
            self.ptree.bind(ev, lambda e: self.start_scan())
        return f

    # --- 画面2: 見つかった機器
    def page_device(self, body):
        f, self.dtree, self.dmsg, foot = self.list_page(
            body, "見つかった機器",
            (("番号", 70), ("機器", 400), ("ベンダーID", 150), ("製品コード", 150), ("リビジョン", 150)))
        self.open_btn = ttk.Button(foot, text="この機器を操作する", style="Main.TButton",
                                   command=self.connect)
        self.open_btn.pack(side="right")
        ttk.Button(foot, text="もう一度スキャン", command=self.start_scan).pack(side="right", padx=self.p(10))
        ttk.Button(foot, text="戻る", command=lambda: self.show(0)).pack(side="left", padx=(0, self.p(14)))
        self.dmsg.pack_forget()
        self.dmsg.pack(side="left")
        self.dtree.bind("<<TreeviewSelect>>", lambda e: self.update_buttons())
        for ev in ("<Double-1>", "<Return>"):
            self.dtree.bind(ev, lambda e: self.connect())
        return f

    def list_page(self, body, title, columns):
        f = ttk.Frame(body, padding=self.p(30))
        ttk.Label(f, text=title, font=(FONT, 16, "bold")).pack(anchor="w", pady=(0, self.p(14)))
        foot = ttk.Frame(f)
        foot.pack(side="bottom", fill="x", pady=(self.p(16), 0))
        msg = tk.Label(foot, font=(FONT, 11, "bold"), anchor="w", justify="left")
        msg.pack(side="left")
        t = ttk.Treeview(f, columns=[c for c, _ in columns], show="headings", selectmode="browse")
        for c, w in columns:
            t.heading(c, text=c, anchor="w")
            t.column(c, width=self.p(w), anchor="w", stretch=False)
        t.pack(fill="both", expand=True)
        return f, t, msg, foot

    def show(self, n):
        self.page = n
        for i, w in enumerate(self.steps):
            w.configure(fg=PCB if i == n else "#6b7a75", font=(FONT, 13, "bold" if i == n else "normal"))
        for i, w in enumerate(self.pages):
            w.pack(fill="both", expand=True) if i == n else w.pack_forget()
        if n == 2:
            self.btn.state(["!disabled"])
            self.btn.pack(side="right", padx=self.p(14))
            self.status.pack(side="right")
        else:
            self.btn.pack_forget()
            self.status.pack_forget()
            self.say(n, "")
            (self.ptree, self.dtree)[n].focus_set()
        self.update_buttons()

    def say(self, page, t, bad=False):
        (self.pmsg, self.dmsg)[page].configure(text=t, fg="#b3261e" if bad else DARK)

    def update_buttons(self):
        busy = self.scan or self.link
        ok = not busy and self.ptree.selection()
        self.scan_btn.state(["!disabled" if ok else "disabled"])
        i = self.dtree.selection()
        usable = bool(self.devices) and all(is_starterkit(d[1], d[2]) for d in self.devices)
        self.open_btn.state(["!disabled" if not busy and i and usable else "disabled"])

    def load_ports(self, select=None):
        ports = adapters()
        if ports == self.ports:
            return
        select = select or next(iter(self.ptree.selection()), None)
        self.ports = ports
        self.ptree.delete(*self.ptree.get_children())
        for name, label, kind, up in ports:
            self.ptree.insert("", "end", iid=name, values=(label, "接続あり" if up else "なし", "", kind))
        self.found = {n: c for n, c in self.found.items() if any(p[0] == n and p[3] for p in ports)}
        self.next_probe = 0
        self.show_found()
        if select and self.ptree.exists(select):
            self.ptree.selection_set(select)
            self.ptree.focus(select)

    def show_found(self):
        for name, _, _, up in self.ports:
            n = self.found.get(name)
            text = "－" if not up else "確認中…" if n is None else f"True（{n}台）" if n else "False"
            self.ptree.set(name, "EtherCAT", text)
            self.ptree.item(name, tags=("yes",) if n else ())

    def update_probe(self):
        """最初の画面を開いている間、3秒ごとに調べ直す"""
        if self.probe:
            if not self.probe.is_alive():
                self.found, self.probe = self.probe.result, None
                self.next_probe = time.monotonic() + 3
                self.show_found()
                hit = next((p[0] for p in self.ports if self.found.get(p[0])), None)
                if hit and not self.ptree.selection():      # 見つかったポートを選んでおく
                    self.ptree.selection_set(hit)
                    self.ptree.focus(hit)
        elif self.page == 0 and not self.scan and time.monotonic() >= self.next_probe:
            self.probe = Probe([p[0] for p in self.ports if p[3]])
            self.probe.start()

    def start_scan(self):
        if self.scan or self.link or not self.ptree.selection():
            return
        self.port = self.ptree.selection()[0]
        self.scan = Scan(self.port)
        self.scan.start()
        self.say(self.page, "スキャンしています…")
        self.update_buttons()

    def scan_done(self):
        scan, self.scan = self.scan, None
        self.devices = scan.devices
        if not self.devices:
            self.auto = False
            self.show(0)
            self.say(0, scan.error or "機器が見つかりません。電源とLANケーブル、選んだLANポートを確認してください", True)
            return
        self._save(self.port)
        self.dtree.delete(*self.dtree.get_children())
        for i, (name, man, code, rev) in enumerate(self.devices):
            label = "EtherCAT StarterKit（AN-229）" if is_starterkit(man, code) else name
            self.dtree.insert("", "end", iid=str(i), values=(i + 1, label, f"0x{man:04X}", f"0x{code:04X}", f"0x{rev:04X}"))
        self.dtree.selection_set("0")
        self.dtree.focus("0")
        self.show(1)
        if all(is_starterkit(d[1], d[2]) for d in self.devices):
            self.say(1, f"{len(self.devices)}台見つかりました")
            if self.auto:
                self.connect()
        else:
            self.say(1, "StarterKit以外の機器があるため、操作できません", True)
        self.auto = False

    def connect(self):
        if self.scan or self.link or not self.open_btn.instate(["!disabled"]):
            return
        self.led = self.buzzer = 0
        self.link = Link(self.port, int(self.dtree.selection()[0]))
        self.link.start()
        self.say(1, "接続しています…")
        self.update_buttons()

    def disconnect(self):
        if self.link:
            self.btn.state(["disabled"])
            self.link.stop.set()

    def close(self):
        self.closing = True
        if self.link:
            self.link.stop.set()            # 終了処理（全消灯）を待ってから閉じる

    # --- 描画の道具
    def p(self, v):
        return round(v * self.k)

    def y(self, v):
        return self.p(v + self.oy)

    def rect(self, x, y, w, h, **kw):
        kw.setdefault("outline", "")
        if "width" in kw:
            kw["width"] = self.p(kw["width"])
        return self.c.create_rectangle(self.p(x), self.y(y), self.p(x + w), self.y(y + h), **kw)

    def oval(self, x, y, r, **kw):
        kw.setdefault("outline", "")
        return self.c.create_oval(self.p(x - r), self.y(y - r), self.p(x + r), self.y(y + r), **kw)

    def text(self, x, y, t, size=11, bold=False, fill=SILK, anchor="center", **kw):
        return self.c.create_text(self.p(x), self.y(y), text=t, fill=fill, anchor=anchor,
                                  font=(FONT, size, "bold" if bold else "normal"), **kw)

    def hot(self, tag, func):
        self.c.tag_bind(tag, "<Button-1>", lambda e: func())
        self.c.tag_bind(tag, "<Enter>",
                        lambda e: self.c.configure(cursor="hand2" if self.connected else ""))
        self.c.tag_bind(tag, "<Leave>", lambda e: self.c.configure(cursor=""))

    # --- EtherCATの状態
    def draw_states(self):
        self.rect(0, 0, self.W, 52, fill="#ffffff")
        self.st = {}
        for i, (v, (name, _, _)) in enumerate(STATES.items()):
            x, tag = 16 + i * 122, f"st{v}"
            if i:
                self.text(x - 11, 24, "→", 11, fill="#6b7a75")
            self.st[v] = (self.rect(x, 9, 100, 30, outline=PCB, width=2, tags=tag),
                          self.text(x + 50, 24, name, 12, True, tags=tag))
            self.hot(tag, lambda v=v: self.set_state(v))
        self.run_lamp = self.oval(514, 24, 8, fill=LED_OFF)
        self.run_text = self.text(530, 24, "", 11, True, fill=DARK, anchor="w")
        self.st_text = self.text(984, 24, "", 11, fill=DARK, anchor="e")

    def set_state(self, v):
        if self.connected:
            self.hint = None
            self.link.target = v

    # --- 基板の絵（実機と同じ並び）
    def draw_board(self):
        self.draw_states()
        self.oy = 52
        self.rect(16, 16, self.W - 32, self.H - self.oy - 32, fill=PCB)
        self.text(960, 44, "AN-229 EtherCAT StarterKit", 13, True, anchor="e")

        # ブザー
        self.text(44, 44, "ブザー（クリックで鳴る／止まる）", 11, True, anchor="w")
        self.bz = self.oval(92, 108, 38, fill=DARK, outline=SILK, width=self.p(2), tags="bz")
        self.oval(92, 108, 7, fill=PCB, tags="bz")
        self.bzt = self.text(146, 108, "", 14, True, anchor="w", tags="bz")
        self.hot("bz", self.click_buzzer)

        # 通信データ
        self.rect(400, 72, 560, 108, fill=PCB_D)
        self.text(416, 92, "通信しているデータ", 11, True, anchor="w")
        self.text(416, 122, "PC → StarterKit", 11, fill=PALE, anchor="w")
        self.text(416, 154, "StarterKit → PC", 11, fill=PALE, anchor="w")
        self.d_led = self.text(566, 122, "", 12, True, anchor="w")
        self.d_bz = self.text(790, 122, "", 12, True, anchor="w")
        self.d_push = self.text(566, 154, "", 12, True, anchor="w")
        self.d_tog = self.text(790, 154, "", 12, True, anchor="w")

        # 左の枠: プッシュスイッチとLED
        self.rect(40, 212, 548, 308, outline=SILK, width=2)
        self.rect(40, 352, 548, 2, fill=SILK)
        self.text(56, 232, "プッシュスイッチ（実機を押すと光る）", 11, True, anchor="w")
        self.sw = []
        for i in range(8):
            x = 58 + i * 65
            self.rect(x, 252, 52, 52, fill=METAL)
            self.sw.append(self.oval(x + 26, 278, 17, fill=DARK))
            self.text(x + 26, 326, f"SW{i + 1}", 11)
        self.text(56, 374, "LED（クリックで点灯／消灯）", 11, True, anchor="w")
        self.leds = []
        for i in range(16):
            x, tag = 54 + i * 32.6, f"led{i}"
            self.rect(x, 392, 32, 82, fill=PCB, tags=tag)       # クリックできる範囲
            self.leds.append(self.rect(x + 6, 398, 20, 40, fill=LED_OFF, outline=SILK, width=1, tags=tag))
            self.text(x + 16, 456, f"D{i + 1}", 10, tags=tag)
            self.hot(tag, lambda i=i: self.click_led(i))
        for x, t, v in ((56, "すべて点灯", 0xFFFF), (186, "すべて消灯", 0)):
            tag = f"all{v}"
            self.rect(x, 482, 118, 28, fill=PCB_D, outline=SILK, width=1, tags=tag)
            self.text(x + 59, 496, t, 11, tags=tag)
            self.hot(tag, lambda v=v: self.set_led(v))

        # 右の枠: トグルスイッチ
        self.rect(606, 212, 354, 308, outline=SILK, width=2)
        self.text(622, 232, "トグルスイッチ（実機の状態）", 11, True, anchor="w")
        self.text(632, 306, "ON", 11, True)
        self.text(632, 416, "OFF", 11, True)
        self.tg = []
        for i in range(6):
            x = 660 + i * 49
            self.rect(x, 280, 34, 162, fill=PCB_D, outline=SILK, width=1)
            self.tg.append(self.rect(x + 5, 326, 24, 70, fill=PALE))
            self.text(x + 17, 464, f"TSW{i + 1}", 10)

    # --- 操作
    def can_output(self):
        if self.connected and self.link.state != OP:
            self.hint = (time.monotonic() + 3, "出力を動かすにはOPを選択")
        return self.connected and self.link.state == OP

    def set_led(self, v):
        if self.can_output():
            self.led = self.link.led = v

    def click_led(self, i):
        self.set_led(self.led ^ (1 << i))

    def click_buzzer(self):
        if self.can_output():
            self.buzzer ^= 1
            self.link.buzzer = self.buzzer

    # --- 定期更新
    def tick(self):
        if self.scan and not self.scan.is_alive() and not self.closing:
            self.scan_done()
        if self.link:
            while True:
                try:
                    kind, data = self.link.events.get_nowait()
                except queue.Empty:
                    break
                if kind == "connected":
                    self.connected = True
                    label = next((p[1] for p in self.ports if p[0] == self.port), "")
                    self.status.configure(text=f"● 接続中（{label}）", fg="#1b7a3d")
                    self.hint = None
                    self.show(2)
                elif kind == "failed":
                    self.hint = (time.monotonic() + 4, data)
                else:
                    self.link = None
                    self.connected = False
                    self.led = self.buzzer = 0
                    self.show(1)
                    self.say(1, data or "切断しました", bool(data))
                    break
        if self.closing and not self.link and not (self.scan and self.scan.is_alive()):
            self.root.destroy()
            return
        if pysoem:
            self.update_probe()
        self.ticks += 1
        if self.page == 0 and pysoem and not self.scan and self.ticks % 50 == 0:
            self.load_ports()               # ケーブルの抜き差しを表示に反映
        self.refresh()
        self.root.after(30, self.tick)

    def refresh(self):
        on = self.connected
        state = self.link.state if on else INIT
        if on and state != OP:
            self.led = self.buzzer = 0
        self.refresh_state(state)
        push = self.link.push if on else None
        tog = self.link.toggle if on else None
        now = (state, self.led, self.buzzer, push, tog)
        if now == self.shown:
            return
        self.shown = now
        c = self.c
        for i, item in enumerate(self.leds):
            c.itemconfigure(item, fill=LED_ON if self.led >> i & 1 else LED_OFF)
        c.itemconfigure(self.bz, fill=CASE if self.buzzer else DARK)
        c.itemconfigure(self.bzt, text="鳴っています" if self.buzzer else "停止中")
        for i, item in enumerate(self.sw):
            c.itemconfigure(item, fill=CASE if (push or 0) >> i & 1 else DARK)
        for i, item in enumerate(self.tg):
            x, st = 665 + i * 49, None if tog is None else tog >> i & 1
            y = 326 if st is None else (286 if st else 366)
            c.coords(item, self.p(x), self.y(y), self.p(x + 24), self.y(y + 70))
            c.itemconfigure(item, fill=PALE if st is None else (CASE if st else METAL))
        h = lambda v, n: "－" if v is None else f"0x{v:0{n}X}"
        c.itemconfigure(self.d_led, text=f"LED_Outputs  {h(self.led if state == OP else None, 4)}")
        c.itemconfigure(self.d_bz, text=f"BUZZER  {self.buzzer if state == OP else '－'}")
        c.itemconfigure(self.d_push, text=f"Push_SW  {h(push, 2)}")
        c.itemconfigure(self.d_tog, text=f"Toggle_SW  {h(tog, 2)}")

    def refresh_state(self, state):
        c, now = self.c, time.monotonic()
        for v, (box, label) in self.st.items():
            c.itemconfigure(box, fill=PCB if v == state else "#ffffff")
            c.itemconfigure(label, fill="#ffffff" if v == state else PCB)
        if self.hint and now > self.hint[0]:
            self.hint = None
        c.itemconfigure(self.st_text, text=self.hint[1] if self.hint else STATES[state][2],
                        fill="#b3261e" if self.hint else DARK)
        c.itemconfigure(self.run_text, text=f"RUN LED: {STATES[state][1]}")
        # RUN LEDの光り方（EtherCATの決まり: 点滅は200 msごと、1回ずつは200 ms点灯・1秒消灯）
        lit = {INIT: False, PREOP: now % 0.4 < 0.2, SAFEOP: now % 1.2 < 0.2, OP: True}[state]
        c.itemconfigure(self.run_lamp, fill="#2fc24a" if lit else "#c9d3cf")

    # --- 前回使ったLANポート
    def _saved(self):
        try:
            with open(CONFIG, encoding="utf-8") as f:
                return json.load(f)["port"]
        except Exception:
            return None

    def _save(self, name):
        try:
            os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
            with open(CONFIG, "w", encoding="utf-8") as f:
                json.dump({"port": name}, f)
        except OSError:
            pass


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    App(root, auto="--connect" in sys.argv)     # --connect: 前回のLANポートで自動接続
    root.mainloop()


if __name__ == "__main__":
    main()
