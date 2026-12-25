# Fly
17 flights across 2025 and 2026. [Download the Reel](https://github.com/mostafamos/Fly/raw/refs/heads/main/Fly.mp4)

Rebuild on Linux with Python 3, g++, unzip and FFmpeg.

```sh
python -m pip install --target libs numpy pillow geographiclib opencv-python-headless
curl -fLs -o relief.zip https://naturalearth.s3.amazonaws.com/10m_raster/NE1_HR_LC_SR_W_DR.zip
unzip relief.zip '*.tif'
PYTHONPATH=libs python prep.py
g++ -O3 -ffast-math -march=native -shared -fPIC globe.cpp -o globe.so
mkdir -p shared
bash render.sh
```

Terrain from Natural Earth. Distances use WGS84 airport coordinates. Aircraft scale and altitude are illustrative.
