set -o pipefail
PYTHONPATH=libs python reel.py 2>progress | ffmpeg -loglevel error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -threads 2 -preset ultrafast -crf 16 -pix_fmt yuv420p -movflags +faststart -y shared/flyaroundtheworld.mp4
