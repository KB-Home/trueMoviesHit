import requests
import re

# ==========================================
# ช่วงที่ 1: กำหนดค่าตัวแปร (Configuration)
# ==========================================
TARGET_URL = "https://kicksball.com/tv/true-movie-hits-412"
OUTPUT_FILE = "playlist.m3u8"  # กำหนดนามสกุลเป็น .m3u8

# ข้อมูลแสดงผลในเพลย์ลิสต์
CHANNEL_NAME = "trueMoviesHit"
CHANNEL_LOGO = "https://kicksball.com/img/proxy?u=https%3A%2F%2Fliveplayback.net%2Fuploads%2F1719803882.png&s=0378d413c819"
GROUP_TITLE = "General"

# รูปแบบการค้นหาลิงก์สตรีม (Regex)
SEARCH_PATTERN = r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)'

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
TIMEOUT_SECONDS = 15


# ==========================================
# ช่วงที่ 2: ฟังก์ชันดึงข้อมูลหน้าเว็บ (Fetch)
# ==========================================
def fetch_html(url, headers, timeout):
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"[Error] ไม่สามารถเชื่อมต่อหน้าเว็บได้: {e}")
        return None


# ==========================================
# ช่วงที่ 3: ฟังก์ชันสกัดลิงก์ (Extract)
# ==========================================
def extract_stream_url(html_content, pattern):
    if not html_content:
        return None
    
    match = re.search(pattern, html_content)
    if match:
        return match.group(1)
    return None


# ==========================================
# ช่วงที่ 4: ฟังก์ชันจัดรูปแบบ M3U8 (Format)
# ==========================================
def format_m3u8(stream_url, name, logo, group):
    m3u8_lines = [
        "#EXTM3U",
        f'#EXTINF:-1 tvg-logo="{logo}" group-title="{group}", {name}',
        stream_url
    ]
    return "\n".join(m3u8_lines) + "\n"


# ==========================================
# ช่วงที่ 5: ฟังก์ชันบันทึกไฟล์ (Save)
# ==========================================
def save_to_file(content, filename):
    with open(filename, "w", encoding="utf-8") as file:
        file.write(content)
    print(f"[Success] สร้างไฟล์ {filename} เรียบร้อยแล้ว")


# ==========================================
# ส่วนควบคุมการทำงานหลัก (Main Execution)
# ==========================================
def main():
    print("กำลังเริ่มต้นประมวลผล...")
    
    # 1. ดึงโค้ดหน้าเว็บ
    html = fetch_html(TARGET_URL, HEADERS, TIMEOUT_SECONDS)
    
    # 2. ค้นหาลิงก์สตรีม
    stream_url = extract_stream_url(html, SEARCH_PATTERN)
    
    # 3. จัดรูปแบบและบันทึกไฟล์
    if stream_url:
        print(f"พบลิงก์สตรีม: {stream_url}")
        m3u8_content = format_m3u8(stream_url, CHANNEL_NAME, CHANNEL_LOGO, GROUP_TITLE)
        save_to_file(m3u8_content, OUTPUT_FILE)
    else:
        print("[Warning] ไม่พบลิงก์สตรีมที่ตรงกับเงื่อนไข")


if __name__ == "__main__":
    main()
