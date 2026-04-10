import yt_dlp
import os
import sys
import re

def strip_track_number(title):
    """
    Remove leading track-number prefixes from a title string.
    Handles patterns like:
      '01. Drake - God's Plan'  -> 'Drake - God's Plan'
      '02 - Kendrick Lamar - HUMBLE' -> 'Kendrick Lamar - HUMBLE'
    """
    return re.sub(r'^\d{1,3}[.\s]*[-\s]*\s*', '', title).strip()


def download_audio(url):
    """
    Downloads audio from a YouTube URL in high quality (320kbps MP3)
    with metadata and artwork embedding.
    """
    # Create 'downloads' folder in current directory
    download_path = os.path.join(os.getcwd(), 'downloads')
    if not os.path.exists(download_path):
        os.makedirs(download_path)

    # Extract info first so we can build a clean filename before downloading
    print(f"\n[*] Fetching metadata for: {url}")
    with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True}) as probe:
        info = probe.extract_info(url, download=False)

    raw_title = info.get('title', 'Unknown')
    clean_title = strip_track_number(raw_title)
    print(f"[*] Saving as: {clean_title}.mp3")

    # 2026 Check: Look for FFmpeg in a local 'ffmpeg/bin' folder or system PATH
    local_ffmpeg = os.path.join(os.getcwd(), 'ffmpeg', 'bin')
    
    ydl_opts = {
        'ffmpeg_location': local_ffmpeg if os.path.exists(local_ffmpeg) else None,
        # Best audio format
        'format': 'bestaudio/best',
        
        # 2026 Compatibility: Specify player clients to bypass modern protections
        'extractor-args': {
            'youtube': {
                'player_client': ['default', 'web_embedded'],
            }
        },

        # Post-processors for conversion and metadata
        'postprocessors': [
            {
                # Extract audio using FFmpeg
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            },
            {
                # Embed metadata (Title, Artist, etc.)
                'key': 'FFmpegMetadata',
                'add_metadata': True,
            },
            {
                # Embed thumbnail as cover art
                'key': 'EmbedThumbnail',
            },
        ],
        
        # Output template — uses the pre-sanitized title, %(ext)s is replaced
        # by the postprocessor (e.g. webm -> mp3) automatically
        'outtmpl': os.path.join(download_path, f'{clean_title}.%(ext)s'),
        
        # Additional settings
        'writethumbnail': True, # Required for EmbedThumbnail
        'quiet': False,
        'no_warnings': False,
        'progress_hooks': [progress_hook],
        'noplaylist': True, # Ensure it only downloads the specific song if a playlist link is provided
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"\n[*] Initializing download for: {url}")
            ydl.download([url])
            print(f"\n[SUCCESS] Your high-quality song is in: {download_path}")
            
            # Clean up the .jpg thumbnail that yt-dlp might leave behind
            # (though normally it's cleaned up by EmbedThumbnail)
    except Exception as e:
        handle_error(e)

def progress_hook(d):
    if d['status'] == 'downloading':
        # Safely parse percentage
        p_str = d.get('_percent_str', '0%').strip().replace('%', '')
        try:
            percent = float(p_str)
        except:
            percent = 0.0
            
        # Create a visual progress bar
        bar_length = 30
        filled = int(bar_length * percent // 100)
        bar = '#' * filled + '-' * (bar_length - filled)
        
        speed = d.get('_speed_str', 'N/A')
        eta = d.get('_eta_str', 'N/A')
        
        # Print the loader on a single line
        sys.stdout.write(f"\r[DOWN] |{bar}| {percent:>5.1f}% | {speed:<10} | ETA: {eta}")
        sys.stdout.flush()
    elif d['status'] == 'finished':
        print("\n[OK] Download complete! Converting to high-quality MP3...")

def handle_error(e):
    error_msg = str(e)
    print(f"\n[ERROR] {error_msg}")
    
    if "ffmpeg" in error_msg.lower():
        print("-" * 50)
        print("CRITICAL: FFmpeg is required for high-quality conversion.")
        print("1. Download FFmpeg from: https://ffmpeg.org/download.html")
        print("2. Add the 'bin' folder to your system's PATH.")
        print("-" * 50)
    elif "yt-dlp" in error_msg.lower() or "signature" in error_msg.lower() or "403" in error_msg.lower():
        print("-" * 50)
        print("TIP: YouTube has likely updated its protections.")
        print("1. Update to the NIGHTLY build: pip install -U --pre yt-dlp")
        print("2. (Highly Recommended) Install Deno: https://deno.land/")
        print("-" * 50)

if __name__ == "__main__":
    # ASCII Art for premium feel
    print("""
    +------------------------------------------+
    |      YouTube High Quality Downloader     |
    +------------------------------------------+
    """)
    
    try:
        youtube_url = input("Link > Enter YouTube link: ").strip()
        print(f"\n[*] URL Received: {youtube_url}", flush=True)
        
        if not youtube_url:
            print("[!] No URL provided. Exiting.")
            sys.exit(0)
            
        download_audio(youtube_url)
        
    except KeyboardInterrupt:
        print("\n[!] Process cancelled by user.")
    except Exception as e:
        print(f"\n[!] Unexpected error: {e}")
