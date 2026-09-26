import yt_dlp
import os

url = input("YouTube URL: ")

os.makedirs("downloads", exist_ok=True)

options = {
    "format": "bestvideo[height<=720]+bestaudio/best",
    "merge_output_format": "mp4",
    "outtmpl": "downloads/%(title)s.%(ext)s",
    "noplaylist": True
}

with yt_dlp.YoutubeDL(options) as ydl:
    ydl.download([url])

print("Download completed!")