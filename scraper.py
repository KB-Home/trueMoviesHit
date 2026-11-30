from playwright.sync_api import sync_playwright

# ==========================================
# ช่วงที่ 1: กำหนดค่าตัวแปร (Configuration)
# ==========================================
TARGET_URL = "https://kicksball.com/tv/true-movie-hits-412"  # ใส่ URL หน้าเว็บของคุณ
OUTPUT_FILE = "playlist.m3u8"

# ตัวระบุตำแหน่งปุ่ม Play (เช่น "button", ".play-btn", หรือ "video")
# ถ้าไม่แน่ใจ ให้ลองใส่ "video" หรือ "button" ดูก่อนครับ
PLAY_BUTTON_SELECTOR = "video" 

CHANNEL_NAME = "True Movies Hit"
CHANNEL_LOGO = "https://kicksball.com/img/proxy?u=https%3A%2F%2Fliveplayback.net%2Fuploads%2F1719803882.png&s=0378d413c819"
GROUP_TITLE = "General"


# ==========================================
# ช่วงที่ 2: ฟังก์ชันเปิดเว็บ คลิก และดักจับลิงก์
# ==========================================
def capture_stream_url(url, button_selector):
    found_urls = []

    with sync_playwright() as p:
        # เปิดเบราว์เซอร์จำลอง
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()

        # ดักฟังทราฟฟิกเครือข่ายที่ลงท้ายหรือมีคำว่า .m3u8
        def handle_request(request):
            if ".m3u8" in request.url:
                found_urls.append(request.url)

        page.on("request", handle_request)

        print(f"กำลังเปิดหน้าเว็บ: {url}")
        try:
            page.goto(url, timeout=30000)
            page.wait_for_timeout(3000)  # รอหน้าเว็บโหลด 3 วินาที

            # ลองคลิกที่ปุ่มหรือตัวเล่นวิดีโอ
            if page.locator(button_selector).first.is_visible():
                print(f"กำลังคลิกที่: {button_selector}")
                page.locator(button_selector).first.click(force=True)
                page.wait_for_timeout(5000)  # รอ 5 วินาทีให้สตรีมโหลด
            else:
                print("ไม่พบปุ่มที่ระบุ กำลังรอการโหลดอัตโนมัติ...")
                page.wait_for_timeout(5000)

        except Exception as e:
            print(f"[Error] เกิดข้อผิดพลาดขณะเปิดเว็บ: {e}")

        browser.close()

    # คืนค่าลิงก์แรกที่เจอ (ถ้ามี)
    return found_urls[0] if found_urls else None


# ==========================================
# ช่วงที่ 3: ฟังก์ชันจัดรูปแบบ M3U8
# ==========================================
def format_m3u8(stream_url, name, logo, group):
    lines = [
        "#EXTM3U",
        f'#EXTINF:-1 tvg-logo="{logo}" group-title="{group}", {name}',
        stream_url
    ]
    return "\n".join(lines) + "\n"


# ==========================================
# ช่วงที่ 4: ฟังก์ชันบันทึกไฟล์
# ==========================================
def save_to_file(content, filename):
    with open(filename, "w", encoding="utf-8") as file:
        file.write(content)
    print(f"[Success] สร้างไฟล์ {filename} เรียบร้อยแล้ว")


# ==========================================
# ส่วนควบคุมการทำงานหลัก (Main Execution)
# ==========================================
def main():
    print("เริ่มต้นทำงานด้วย Playwright...")
    stream_url = capture_stream_url(TARGET_URL, PLAY_BUTTON_SELECTOR)

    if stream_url:
        print(f"พบลิงก์สตรีม: {stream_url}")
        m3u8_content = format_m3u8(stream_url, CHANNEL_NAME, CHANNEL_LOGO, GROUP_TITLE)
        save_to_file(m3u8_content, OUTPUT_FILE)
    else:
        print("[Warning] ไม่พบลิงก์ .m3u8")


if __name__ == "__main__":
    main()
