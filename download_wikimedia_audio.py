#!/usr/bin/env python3
"""
Phase 1: Wikimedia Commons Audio Downloader
Downloads specific high-quality audio files for noir detective production:
- Sound of light rainfall.ogg
- Jazz piano over II-V-I on C.ogg
"""
import os
import sys
import requests
import json

# ANSI color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_styled(text, style=None):
    """Print text with optional styling."""
    if style and os.name != 'nt':  # Only use colors on non-Windows systems
        print(f"{style}{text}{Colors.ENDC}")
    else:
        print(text)

def search_wikimedia_file(filename):
    """Search for a specific file on Wikimedia Commons."""
    try:
        print(f"🔍 Searching for: {filename}")
        
        headers = {
            'User-Agent': 'Noir-Audio-Downloader/1.0 (https://github.com/aws/amazon-q-developer-cli; educational-use)'
        }
        
        # Search for the specific file
        api_url = "https://commons.wikimedia.org/w/api.php"
        params = {
            'action': 'query',
            'titles': f'File:{filename}',
            'prop': 'imageinfo',
            'iiprop': 'url|size|mime',
            'format': 'json'
        }
        
        response = requests.get(api_url, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        pages = data.get('query', {}).get('pages', {})
        
        for page_id, page_info in pages.items():
            if page_id != '-1':  # File exists
                imageinfo = page_info.get('imageinfo', [])
                if imageinfo:
                    file_info = imageinfo[0]
                    print_styled(f"✅ Found {filename}", Colors.GREEN)
                    print(f"   Size: {file_info.get('size', 0):,} bytes")
                    print(f"   MIME: {file_info.get('mime', 'unknown')}")
                    return file_info.get('url')
        
        print_styled(f"❌ File not found: {filename}", Colors.RED)
        return None
        
    except Exception as e:
        print_styled(f"❌ Error searching for {filename}: {e}", Colors.RED)
        return None

def download_file(url, local_filename):
    """Download file from URL."""
    try:
        print(f"📥 Downloading {local_filename}...")
        
        headers = {
            'User-Agent': 'Noir-Audio-Downloader/1.0 (https://github.com/aws/amazon-q-developer-cli; educational-use)'
        }
        
        response = requests.get(url, headers=headers, stream=True, timeout=60)
        response.raise_for_status()
        
        with open(local_filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        print_styled(f"✅ Downloaded {local_filename}", Colors.GREEN)
        return True
        
    except Exception as e:
        print_styled(f"❌ Error downloading {local_filename}: {e}", Colors.RED)
        return False

def main():
    print_styled("\\n🌐 WIKIMEDIA COMMONS AUDIO DOWNLOADER 📥", Colors.HEADER + Colors.BOLD)
    print("Phase 1: Downloading specific high-quality audio files for noir production")
    
    # Define the specific files to download
    target_files = {
        "Sound of light rainfall.ogg": "light_rainfall.ogg",
        "Jazz piano over II-V-I on C.ogg": "jazz_piano_ii_v_i.ogg"
    }
    
    downloaded_files = {}
    
    print_styled("\\n🎵 Downloading noir audio files from Wikimedia Commons...", Colors.BLUE)
    
    for wikimedia_filename, local_filename in target_files.items():
        # Search for the file and get download URL
        download_url = search_wikimedia_file(wikimedia_filename)
        
        if download_url:
            # Download the file
            if download_file(download_url, local_filename):
                downloaded_files[wikimedia_filename] = local_filename
                
                # Get file info
                try:
                    file_size = os.path.getsize(local_filename)
                    print(f"   Local file: {local_filename} ({file_size:,} bytes)")
                except:
                    pass
        
        print()  # Add spacing between files
    
    # Summary
    print_styled("📊 Download Summary:", Colors.BLUE)
    if downloaded_files:
        print_styled(f"✅ Successfully downloaded {len(downloaded_files)} files:", Colors.GREEN)
        for original, local in downloaded_files.items():
            print(f"  • {original} → {local}")
        
        print("\\n🎬 Ready for Phase 2: Audio mixing and composition")
        print("Run: ./create_final_noir_composition.py")
        
        # Save download info for the mixing script
        download_info = {
            "downloaded_files": downloaded_files,
            "status": "success",
            "file_count": len(downloaded_files)
        }
        
        with open("downloaded_audio_info.json", "w") as f:
            json.dump(download_info, f, indent=2)
        
        print_styled("💾 Download info saved to downloaded_audio_info.json", Colors.GREEN)
        
    else:
        print_styled("❌ No files downloaded successfully", Colors.RED)
        print("Please check the file names and try again")
    
    print("\\n📝 Attribution: Files from Wikimedia Commons under Creative Commons licenses")

if __name__ == "__main__":
    main()
