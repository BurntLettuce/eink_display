# eink_display

![Preview](docs/preview.png)

## Setup

1. Flash Raspberry Pi OS Lite (enable SSH + WiFi)

2. Enable SPI and I2C
   ```
   sudo raspi-config
   ```

3. Get Waveshare's drivers
   ```
   wget https://www.waveshare.net/w/upload/3/3e/Touch_e-Paper_Code.zip
   sudo apt install -y unzip
   unzip Touch_e-Paper_Code.zip -d Touch_e-Paper_Code
   cp -r Touch_e-Paper_Code/python/lib/TP_lib .
   ```
   should end up with:
   ```
   eink_display/
     TP_lib/
     eink_display/
     requirements.txt
     ...
   ```

4. Install dependencies
   ```
   cd eink_display
   sudo apt install -y python3-pip
   sudo apt install -y python3-smbus
   sudo apt install -y python3-numpy
   sudo apt install -y fonts-freefont-ttf
   pip3 install -r requirements.txt
   ```

5. Local config
   ```
   cp eink_display/config.example.py eink_display/config.py
   ```
   Set Worker URL in `eink_display/config.py`:
   ```python
   PROXY_URL = "https://lastfm-now-playing-proxy.<your-subdomain>.workers.dev"
   ```

6. Testing
   ```
   python3 -m eink_display.main
   ```

7. Install as background service
   ```
   sudo cp eink_display.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now eink_display
   ```

## Touch

- **Tap**: new random face

## Files

```
eink_display/
  .gitignore
  README.md
  eink_display.service
  requirements.txt
  docs/
    preview.png
  eink_display/
    __init__.py
    config.example.py
    display.py
    lastfm.py
    main.py
    touch.py
```
