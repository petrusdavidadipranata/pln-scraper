import asyncio
from fastapi import FastAPI
from mangum import Mangum
from playwright.async_api import async_playwright

app = FastAPI()

async def scrape_logic(customer_id: str, phone: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--single-process",
                "--disable-gpu"
            ]
        )
        # Gunakan User Agent asli agar tidak langsung diblokir
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        try:
            # Tambahkan wait_until='networkidle' agar memastikan script iklan/pelacak selesai load
            await page.goto("https://www.hotelmurah.com/pulsa/pln", wait_until="networkidle", timeout=60000)
            
            # Tunggu selector muncul sebelum mengisi
            await page.wait_for_selector("#id_pelanggan", timeout=15000)
            
            await page.fill("#id_pelanggan", customer_id)
            await page.fill("#nohp_input", phone)
            
            # Gunakan click biasa atau dispatch event jika tombol terhalang
            await page.click("#buttonsearch")
            
            # Tunggu hasil muncul
            await page.wait_for_selector("#detail-tagihan", state="visible", timeout=20000)
            
            data = {
                "id_pelanggan": await page.inner_text("#id"),
                "nama": await page.inner_text("#nama"),
                "tagihan": await page.inner_text("#tagihan"),
                "periode": await page.inner_text("#periode")
            }
            return data
        except Exception as e:
            # Ambil screenshot untuk debugging (opsional, akan muncul di log jika dikonversi ke base64)
            print(f"Error saat scraping: {str(e)}")
            raise e
        finally:
            await browser.close()

@app.get("/check")
async def check_api(id: str, phone: str = "081234567890"):
    try:
        data = await scrape_logic(id, phone)
        return {"status": "success", "data": data}
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Handler untuk AWS Lambda

handler = Mangum(app)
