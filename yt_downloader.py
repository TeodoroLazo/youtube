import argparse
import os
import shutil
import sys
from yt_dlp import YoutubeDL


def _find_ffmpeg():
    import subprocess
    for env in ("Path", "PATH"):
        for val in os.environ.get(env, "").split(os.pathsep):
            candidate = os.path.join(val, "ffmpeg.exe")
            if os.path.isfile(candidate):
                return candidate
    try:
        result = subprocess.run(
            ["powershell", "-Command",
             "[Environment]::GetEnvironmentVariable('Path','Machine') + ';' + "
             "[Environment]::GetEnvironmentVariable('Path','User')"],
            capture_output=True, text=True, timeout=10
        )
        for val in result.stdout.strip().split(";"):
            candidate = os.path.join(val, "ffmpeg.exe")
            if os.path.isfile(candidate):
                return candidate
    except Exception:
        pass
    return shutil.which("ffmpeg")


def progress_hook(d):
    if d["status"] == "downloading":
        pct = d.get("_percent_str", "N/A")
        speed = d.get("_speed_str", "N/A")
        eta = d.get("_eta_str", "N/A")
        sys.stdout.write(f"\r  Descargando... {pct} | Velocidad: {speed} | ETA: {eta}    ")
        sys.stdout.flush()
    elif d["status"] == "finished":
        print(f"\n  Descarga completada. Procesando...")


def download_video(url, output_dir=None, format_opt="best", audio_only=False):
    if output_dir is None:
        output_dir = os.path.join(os.path.expanduser("~"), "Downloads", "YouTube")

    os.makedirs(output_dir, exist_ok=True)

    output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

    ffmpeg_path = _find_ffmpeg()

    if audio_only:
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": output_template,
            "progress_hooks": [progress_hook],
            "ffmpeg_location": ffmpeg_path,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],
        }
    elif format_opt == "mp4":
        ydl_opts = {
            "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "outtmpl": output_template,
            "progress_hooks": [progress_hook],
            "ffmpeg_location": ffmpeg_path,
            "merge_output_format": "mp4",
        }
    else:
        ydl_opts = {
            "format": "bestvideo+bestaudio/best",
            "outtmpl": output_template,
            "progress_hooks": [progress_hook],
            "ffmpeg_location": ffmpeg_path,
            "merge_output_format": "mp4",
        }

    print(f"  URL: {url}")
    print(f"  Destino: {output_dir}")
    print(f"  Modo: {'Solo audio (mp3)' if audio_only else 'Video + audio'}")

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = info.get("title", "Desconocido")
        duration = info.get("duration", 0)
        mins, secs = divmod(duration, 60)
        print(f"\n  Titulo: {title}")
        print(f"  Duracion: {mins}m {secs}s")
        print(f"  Guardado en: {output_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Descargador de videos de YouTube",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python yt_downloader.py https://www.youtube.com/watch?v=XXXX
  python yt_downloader.py https://www.youtube.com/watch?v=XXXX --audio
  python yt_downloader.py https://www.youtube.com/watch?v=XXXX --output ./mis_videos
  python yt_downloader.py https://www.youtube.com/watch?v=XXXX --format mp4
        """,
    )
    parser.add_argument("url", help="URL del video de YouTube")
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Directorio de salida (por defecto: ~/Downloads/YouTube)",
    )
    parser.add_argument(
        "--format", "-f",
        default="best",
        choices=["best", "mp4"],
        help='Formato de descarga: "best" (mejor calidad) o "mp4"',
    )
    parser.add_argument(
        "--audio", "-a",
        action="store_true",
        help="Descargar solo audio en formato MP3",
    )

    args = parser.parse_args()

    print("=" * 50)
    print("  YouTube Downloader")
    print("=" * 50)

    download_video(
        url=args.url,
        output_dir=args.output,
        format_opt=args.format,
        audio_only=args.audio,
    )


if __name__ == "__main__":
    main()