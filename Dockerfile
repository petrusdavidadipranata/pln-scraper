# Gunakan base image yang sudah berisi browser engine
FROM mcr.microsoft.com/playwright/python:v1.58.0-jammy

# Install AWS Lambda Runtime Interface Client (RIC) agar Docker bisa jalan di Lambda
RUN pip install awslambdaric

# Tentukan direktori kerja
WORKDIR /var/task

# Copy requirements dan install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install browser Playwright secara spesifik di folder yang bisa diakses Lambda
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
RUN playwright install chromium

# Copy file kode aplikasi
COPY app.py .

# Beri izin akses untuk folder home (penting untuk Lambda)
ENV HOME=/tmp

# Set entrypoint untuk Lambda Runtime
ENTRYPOINT [ "/usr/bin/python", "-m", "awslambdaric" ]
CMD [ "app.handler" ]
