import asyncio
from fastapi import FastAPI
from mangum import Mangum
from playwright.async_api import async_playwright

app = FastAPI()

async def scrape_logic(customer_id: str, phone: str):
    async with async_playwright() as p:
        # Argumen khusus untuk lingkungan server/lambda
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--single-process"
            ]
        )
        context = await browser.new_context(user_agent="Mozilla/5.0...")
        page = await context.new_page()
        
        try:
            await page.goto("https://www.hotelmurah.com/pulsa/pln", timeout=60000)
            await page.fill("#id_pelanggan", customer_id)
            await page.fill("#nohp_input", phone)
            await page.click("#buttonsearch")
            
            await page.wait_for_selector("#detail-tagihan", state="visible", timeout=15000)
            
            data = {
                "id_pelanggan": await page.inner_text("#id"),
                "nama": await page.inner_text("#nama"),
                "tagihan": await page.inner_text("#tagihan"),
                "periode": await page.inner_text("#periode")
            }
            return data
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