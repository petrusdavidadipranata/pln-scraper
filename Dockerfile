# Gunakan versi AL2023 yang lebih baru
FROM public.ecr.aws/lambda/python:3.11-al2023

# Install dependencies sistem yang dibutuhkan Chromium di Amazon Linux 2023
RUN dnf install -y \
    atk cups-libs gtk3 libXcomposite libXcursor libXdamage libXext \
    libXi libXrandr libXscrnsaver libXtst pango at-spi2-atk \
    libXshmfence alsa-lib nss mesa-libgbm

# Install python libraries
COPY requirements.txt .
RUN pip install -r requirements.txt

# Set HOME agar Playwright bisa menginstal browser di lokasi yang benar
ENV PLAYWRIGHT_BROWSERS_PATH=/var/lang/playwright-browsers

# Install Playwright browser Chromium
RUN playwright install chromium

# Copy code
COPY app.py .

# Command untuk Lambda
CMD ["app.handler"]