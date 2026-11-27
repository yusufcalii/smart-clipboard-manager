import ctypes
import json
import os
import threading
import time
from datetime import datetime

HISTORY_FILE = "clipboard_history.json"
MAX_ITEMS = 50
CF_UNICODETEXT = 13

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

user32.OpenClipboard.argtypes = [ctypes.c_void_p]
user32.OpenClipboard.restype = ctypes.c_bool
user32.GetClipboardData.argtypes = [ctypes.c_uint]
user32.GetClipboardData.restype = ctypes.c_void_p
user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
user32.SetClipboardData.restype = ctypes.c_void_p
user32.EmptyClipboard.restype = ctypes.c_bool
user32.CloseClipboard.restype = ctypes.c_bool

kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
kernel32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = ctypes.c_void_p


class ClipboardManager:
    def __init__(self):
        self.history = self.load_history()
        self.last_text = self.get_clipboard()
        self.running = True
        self.lock = threading.Lock()

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def save_history(self):
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(self.history[:MAX_ITEMS], f, ensure_ascii=False, indent=2)

    def get_clipboard(self):
        text = ""
        if user32.OpenClipboard(None):
            try:
                handle = user32.GetClipboardData(CF_UNICODETEXT)
                if handle:
                    ptr = kernel32.GlobalLock(handle)
                    if ptr:
                        text = ctypes.wstring_at(ptr)
                        kernel32.GlobalUnlock(handle)
            finally:
                user32.CloseClipboard()
        return text

    def set_clipboard(self, text):
        data = text.encode("utf-16-le") + b"\x00\x00"
        h_mem = kernel32.GlobalAlloc(0x0042, len(data))
        ptr = kernel32.GlobalLock(h_mem)
        ctypes.memmove(ptr, data, len(data))
        kernel32.GlobalUnlock(h_mem)

        if user32.OpenClipboard(None):
            try:
                user32.EmptyClipboard()
                user32.SetClipboardData(CF_UNICODETEXT, h_mem)
                self.last_text = text
            finally:
                user32.CloseClipboard()

    def categorize(self, text):
        stripped = text.strip()
        if stripped.startswith(("http://", "https://", "www.")):
            return "URL"
        code_tokens = ("def ", "class ", "import ", "public ", "{", "}", "SELECT ", "git ")
        if any(token in stripped for token in code_tokens):
            return "KOD"
        return "METİN"

    def watch_clipboard(self):
        while self.running:
            current = self.get_clipboard()
            if current and current != self.last_text:
                with self.lock:
                    self.last_text = current
                    entry = {
                        "category": self.categorize(current),
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "content": current,
                    }
                    self.history = [item for item in self.history if item["content"] != current]
                    self.history.insert(0, entry)
                    self.save_history()
            time.sleep(0.8)

    def list_items(self, keyword=""):
        with self.lock:
            filtered = [
                item for item in self.history
                if keyword.lower() in item["content"].lower()
                or keyword.lower() in item["category"].lower()
            ]
        if not filtered:
            print("\n[!] Eşleşen kayıt bulunamadı.")
            return

        print("\n--- PANO GEÇMİŞİ ---")
        for idx, item in enumerate(filtered, start=1):
            preview = item["content"].replace("\n", " ")[:60]
            print(f"[{idx}] ({item['category']}) {item['timestamp']} -> {preview}")

    def copy_by_index(self, index):
        with self.lock:
            if 1 <= index <= len(self.history):
                selected = self.history[index - 1]["content"]
                self.set_clipboard(selected)
                print(f"\n[+] #{index} numaralı kayıt panoya kopyalandı!")
            else:
                print("\n[!] Geçersiz sıra numarası.")

    def run_cli(self):
        watcher = threading.Thread(target=self.watch_clipboard, daemon=True)
        watcher.start()

        print("=== Akıllı Pano Yöneticisi Başlatıldı ===")
        print("Arka planda kopyaladığınız metinler otomatik kaydediliyor.")

        while self.running:
            print("\nKomutlar: [L] Listele | [A] Ara | [K] Kopyala | [T] Temizle | [Q] Çıkış")
            cmd = input("Seçiminiz: ").strip().lower()

            if cmd == "l":
                self.list_items()
            elif cmd == "a":
                kw = input("Aranacak kelime veya kategori (URL/KOD/METİN): ").strip()
                self.list_items(kw)
            elif cmd == "k":
                try:
                    num = int(input("Panoya kopyalanacak kayıt numarası: "))
                    self.copy_by_index(num)
                except ValueError:
                    print("\n[!] Lütfen geçerli bir sayı girin.")
            elif cmd == "t":
                with self.lock:
                    self.history = []
                    self.save_history()
                print("\n[+] Pano geçmişi temizlendi.")
            elif cmd == "q":
                self.running = False
                print("Çıkış yapılıyor...")
            else:
                print("\n[!] Bilinmeyen komut.")


if __name__ == "__main__":
    app = ClipboardManager()
    app.run_cli()