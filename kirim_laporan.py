import csv
import io
import os
from datetime import datetime
from zoneinfo import ZoneInfo
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]  # -5146476275
CSV_URL = os.environ["DASHBOARD_CSV_URL"]  # Link CSV hasil Copy link address


def ambil_data_csv(url: str) -> list[dict]:
    resp = requests.get(url, timeout=25)
    resp.raise_for_status()
    resp.encoding = "utf-8-sig"
    reader = csv.DictReader(io.StringIO(resp.text))
    return list(reader)


def susun_laporan(rows: list[dict]) -> str:
    # Sesuaikan nama kolom di bawah ini dengan header kolom persis pada Google Sheet Anda
    # Contoh logika umum rekap status order:
    total_order = len(rows)

    def count_status(target: str) -> int:
        return sum(
            1
            for r in rows
            if any(
                target in str(v).strip().lower()
                for v in r.values()
                if v is not None
            )
        )

    done_cnt = count_status("done") + count_status("selesai")
    ogp_cnt = count_status("ogp") + count_status("on going")
    jt_cnt = count_status("jt")
    input_cnt = count_status("input")

    persen_done = (done_cnt / total_order * 100) if total_order else 0.0
    waktu_wib = datetime.now(ZoneInfo("Asia/Jakarta")).strftime("%d %b %Y %H:%M WIB")

    return (
        "<b>📊 Laporan Delivery Project Diskominfo Kota Probolinggo</b>\n"
        f"<i>Update: {waktu_wib}</i>\n\n"
        f"• <b>Total Order:</b> {total_order}\n"
        f"• <b>Input Order:</b> {input_cnt}\n"
        f"• <b>JT (Jaringan):</b> {jt_cnt}\n"
        f"• <b>OGP:</b> {ogp_cnt}\n"
        f"• <b>Done Total:</b> {done_cnt} ({persen_done:.1f}%)\n\n"
        '🔗 <a href="https://dediriant3-a11y.github.io/probolinggo/">Buka Dashboard</a>'
    )


def kirim_telegram(pesan: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": pesan,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()


if __name__ == "__main__":
    data = ambil_data_csv(CSV_URL)
    teks = susun_laporan(data)
    kirim_telegram(teks)
    print("Laporan berhasil dikirim ke grup Telegram.")
