"""Chuông trên laptop và tin nhắn Telegram.

Cấu hình trong file .env ở thư mục gốc của repo (đã có trong .gitignore):
    TELEGRAM_BOT_TOKEN=...
    TELEGRAM_CHAT_ID=...
Chạy trực tiếp để xem chat id và gửi thử:  python demo/notify.py
"""
import json
import os
import pathlib
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ENV_FILE = pathlib.Path(__file__).resolve().parents[1] / ".env"


def load_settings(path=ENV_FILE):
    values = {}
    if path.exists():
        for row in path.read_text(encoding="utf-8-sig").splitlines():
            if "=" in row and not row.lstrip().startswith("#"):
                k, v = row.split("=", 1)
                values[k.strip()] = v.strip().strip("\"'")
    return tuple(os.environ.get(k) or values.get(k, "")
                 for k in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"))


def call(token, method, **params):
    """Gọi Bot API. Lỗi trả về không kèm URL, vì URL chứa token."""
    data = urllib.parse.urlencode(params).encode()
    try:
        with urllib.request.urlopen(
                f"https://api.telegram.org/bot{token}/{method}", data=data, timeout=8) as r:
            return json.load(r)["result"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Telegram trả lỗi HTTP {e.code}") from None
    except (OSError, ValueError):
        raise RuntimeError("không kết nối được Telegram") from None


class Telegram:
    def __init__(self, token, chat_id):
        self.token, self.chat_id = token, chat_id

    def send(self, text, on_done, tries=3):
        """Gửi ở luồng riêng để không chặn việc theo dõi. on_done(lỗi hoặc None)."""
        def work():
            for i in range(tries):
                try:
                    call(self.token, "sendMessage", chat_id=self.chat_id, text=text)
                    return on_done(None)
                except RuntimeError as e:
                    error = str(e)
                    if i < tries - 1:
                        time.sleep(2)
            on_done(error)
        threading.Thread(target=work, daemon=True).start()


class Bell:
    """Kêu lặp lại trong lúc ringing=True."""

    def __init__(self, mute=False):
        self.ringing = False
        if not mute:
            threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        try:
            import winsound
        except ImportError:
            winsound = None
        while True:
            if not self.ringing:
                time.sleep(0.1)
            elif winsound:
                try:
                    winsound.Beep(1100, 300)
                    winsound.Beep(800, 300)
                except RuntimeError:
                    time.sleep(0.5)
            else:
                print("\a", end="", flush=True)
                time.sleep(0.6)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    token, chat_id = load_settings()
    if not token:
        sys.exit(f"Chưa có TELEGRAM_BOT_TOKEN trong {ENV_FILE}")
    try:
        if not chat_id:
            chats = {u["message"]["chat"]["id"]: u["message"]["chat"].get("first_name", "")
                     for u in call(token, "getUpdates") if "message" in u}
            if not chats:
                sys.exit("Chưa thấy ai nhắn cho bot. Mở bot, bấm Start, rồi chạy lại.")
            for cid, name in chats.items():
                print(f"TELEGRAM_CHAT_ID={cid}   ({name})")
            print("Chép dòng của người nhận vào .env rồi chạy lại để gửi thử.")
            return
        call(token, "sendMessage", chat_id=chat_id, text="SafeNest: tin nhắn thử.")
        print("Đã gửi tin thử.")
    except RuntimeError as e:
        sys.exit(f"Lỗi: {e}")


if __name__ == "__main__":
    main()
