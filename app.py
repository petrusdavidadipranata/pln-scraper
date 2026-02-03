import asyncio
import boto3
from fastapi import FastAPI, Header, HTTPException, Depends
from mangum import Mangum
from playwright.async_api import async_playwright

app = FastAPI()

# Inisialisasi DynamoDB
# Lambda akan otomatis menggunakan Region tempat dia berada
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('UserApiKeys')

async def verify_api_key(x_api_key: str = Header(None)):
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API Key tidak ditemukan di Header")
    
    # Cek apakah API Key ada di DynamoDB
    try:
        response = table.get_item(Key={'api_key': x_api_key})
        if 'Item' not in response:
            raise HTTPException(status_code=403, detail="API Key tidak valid atau tidak terdaftar")
        
        # Opsi: Cek status jika kamu ingin bisa menonaktifkan user manual di DB
        if response['Item'].get('status') != 'active':
            raise HTTPException(status_code=403, detail="API Key ini sudah tidak aktif")
            
    except Exception as e:
        print(f"Database Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Gagal memverifikasi API Key")
    
    return x_api_key

async def scrape_logic(customer_id: str, phone: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--single-process",
                "--disable-gpu",
                "--no-zygote"
            ]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        try:
            # Akses situs
            await page.goto("https://www.hotelmurah.com/pulsa/pln", wait_until="networkidle", timeout=60000)
            
            # Isi form
            await page.wait_for_selector("#id_pelanggan", timeout=15000)
            await page.fill("#id_pelanggan", customer_id)
            await page.fill("#nohp_input", phone)
            await page.click("#buttonsearch")
            
            # Tunggu hasil
            await page.wait_for_selector("#detail-tagihan", state="visible", timeout=20000)
            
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
async def check_api(id: str, phone: str = "081234567890", api_key: str = Depends(verify_api_key)):
    try:
        data = await scrape_logic(id, phone)
        return {"status": "success", "data": data}
    except Exception as e:
        return {"status": "error", "message": str(e)}

handler = Mangum(app)
