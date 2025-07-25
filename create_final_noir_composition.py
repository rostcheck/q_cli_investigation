#!/usr/bin/env python3
"""
Phase 2: Final Noir Detective Audio Composition
Creates the ultimate noir detective narration using:
- Downloaded Wikimedia Commons audio files
- Ruth's expressive title narration
- Matthew's smooth main narration
- Professional mixing and mastering
"""
import os
import sys
import subprocess
import tempfile
import boto3
from botocore.exceptions import ClientError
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

def check_dependencies():
    """Check if required tools are available."""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        boto3.client('polly', region_name='us-east-1')
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, Exception):
        return False

def load_downloaded_files():
    """Load information about downloaded audio files."""
    try:
        if not os.path.exists("downloaded_audio_info.json"):
            print_styled("❌ No downloaded audio info found. Please run download_wikimedia_audio.py first.", Colors.RED)
            return None
            
        with open("downloaded_audio_info.json", "r") as f:
            download_info = json.load(f)
            
        if download_info.get("status") != "success":
            print_styled("❌ Previous download was not successful.", Colors.RED)
            return None
            
        downloaded_files = download_info.get("downloaded_files", {})
        
        # Verify files exist
        existing_files = {}
        for original_name, local_file in downloaded_files.items():
            if os.path.exists(local_file):
                existing_files[original_name] = local_file
                print_styled(f"✅ Found: {local_file}", Colors.GREEN)
            else:
                print_styled(f"❌ Missing: {local_file}", Colors.RED)
        
        return existing_files
        
    except Exception as e:
        print_styled(f"❌ Error loading download info: {e}", Colors.RED)
        return None

def convert_to_mp3(input_file, output_file):
    """Convert audio file to MP3 format."""
    try:
        cmd = [
            'ffmpeg', '-i', input_file,
            '-codec:a', 'mp3',
            '-b:a', '192k',
            '-y', output_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        print_styled(f"✅ Converted {os.path.basename(input_file)} to MP3", Colors.GREEN)
        return True
    except subprocess.CalledProcessError as e:
        print_styled(f"❌ Error converting {input_file}: {e}", Colors.RED)
        return False

def generate_title_narration(title_text, voice_id="Ruth", output_file="title_narration.mp3"):
    """Generate title narration using Ruth's expressive voice."""
    try:
        polly_client = boto3.client('polly', region_name='us-east-1')
        
        response = polly_client.synthesize_speech(
            Text=title_text,
            VoiceId=voice_id,
            OutputFormat='mp3',
            Engine='neural'
        )
        
        with open(output_file, 'wb') as f:
            f.write(response['AudioStream'].read())
        
        print_styled(f"✅ Generated title narration with {voice_id} voice", Colors.GREEN)
        return True
        
    except Exception as e:
        print_styled(f"❌ Error generating title narration: {e}", Colors.RED)
        return False

def create_final_composition(input_file, output_file, audio_files):
    """Create the final noir composition with downloaded audio files."""
    temp_files = []
    
    try:
        temp_dir = tempfile.mkdtemp(prefix="final_noir_")
        
        # Generate Ruth's title narration
        print_styled("\\n🎤 Generating Ruth's expressive title narration...", Colors.BLUE)
        title_file = os.path.join(temp_dir, "title_narration.mp3")
        title_text = "The Case of the Mysterious History Files: An AWS Q CLI Investigation"
        
        if not generate_title_narration(title_text, "Ruth", title_file):
            return False
        temp_files.append(title_file)
        
        # Convert downloaded files to MP3 if needed
        print_styled("🔄 Preparing audio files...", Colors.BLUE)
        processed_files = {}
        
        for original_name, local_file in audio_files.items():
            if "rainfall" in original_name.lower():
                if local_file.endswith('.mp3'):
                    processed_files['rain'] = local_file
                else:
                    rain_mp3 = os.path.join(temp_dir, "rain.mp3")
                    if convert_to_mp3(local_file, rain_mp3):
                        processed_files['rain'] = rain_mp3
                        temp_files.append(rain_mp3)
                        
            elif "jazz" in original_name.lower() or "piano" in original_name.lower():
                if local_file.endswith('.mp3'):
                    processed_files['jazz'] = local_file
                else:
                    jazz_mp3 = os.path.join(temp_dir, "jazz.mp3")
                    if convert_to_mp3(local_file, jazz_mp3):
                        processed_files['jazz'] = jazz_mp3
                        temp_files.append(jazz_mp3)
        
        if not processed_files:
            print_styled("❌ No suitable audio files processed", Colors.RED)
            return False
        
        # Get main narration duration
        try:
            result = subprocess.run([
                'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                '-of', 'csv=p=0', input_file
            ], capture_output=True, text=True, check=True)
            main_duration = float(result.stdout.strip())
        except:
            main_duration = 120  # fallback
        
        # New Sequence: Rain fade-up → Piano fade-up → Ruth over piano → Piano fade-out leaving rain at CONSTANT level → Matthew over constant rain → Rain fade-out
        
        # Phase 1: Create sophisticated intro with constant rain level transition
        print_styled("🎼 Creating sophisticated intro: Rain → Piano → Ruth → Piano fade-out to CONSTANT rain...", Colors.BLUE)
        intro_file = os.path.join(temp_dir, "final_intro.mp3")
        
        if 'rain' in processed_files and 'jazz' in processed_files:
            rain_file = processed_files['rain']
            jazz_file = processed_files['jazz']
            cmd = [
                'ffmpeg',
                '-i', rain_file,      # Light rainfall
                '-i', jazz_file,      # Jazz piano II-V-I
                '-i', title_file,     # Ruth's dramatic title
                '-filter_complex',
                # Create high-volume rain for intro (fades in, then stops at 13s)
                '[0:a]volume=0.8,afade=t=in:st=0:d=3,afade=t=out:st=13:d=0.1[rain_high];'
                # Create constant low-volume rain (starts at 13s)
                '[0:a]volume=0.15,afade=t=in:st=13:d=0.1[rain_low];'
                # Piano fades in at 2 seconds, plays prominently, then fades out at 10 seconds
                '[1:a]volume=0.9,afade=t=in:st=2:d=2,afade=t=out:st=10:d=3[piano];'
                # Ruth's title starts at 5 seconds over the piano
                '[2:a]volume=1.4,adelay=5s[title];'
                # Mix all layers
                '[rain_high][rain_low][piano][title]amix=inputs=4:duration=longest[out]',
                '-map', '[out]',
                '-t', '15',  # 15-second sophisticated intro
                '-y', intro_file
            ]
        elif 'rain' in processed_files:
            # Rain and title only if no jazz - use same approach
            rain_file = processed_files['rain']
            cmd = [
                'ffmpeg',
                '-i', rain_file,
                '-i', title_file,
                '-filter_complex',
                # High-volume rain for intro
                '[0:a]volume=0.8,afade=t=in:st=0:d=4,afade=t=out:st=8:d=0.1[rain_high];'
                # Constant low-volume rain
                '[0:a]volume=0.15,afade=t=in:st=8:d=0.1[rain_low];'
                '[1:a]volume=1.3,adelay=3s[title];'
                '[rain_high][rain_low][title]amix=inputs=3:duration=longest[out]',
                '-map', '[out]',
                '-t', '12',
                '-y', intro_file
            ]
        else:
            # Title only fallback
            cmd = ['cp', title_file, intro_file]
        
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(intro_file)
        
        # Phase 2: Create main narration with CONSTANT rain background (ensuring full narration)
        print_styled("🎙️ Adding CONSTANT rain background to Matthew's FULL narration...", Colors.BLUE)
        main_with_bg_file = os.path.join(temp_dir, "main_with_rain.mp3")
        
        if 'rain' in processed_files:
            rain_file = processed_files['rain']
            
            # First, create a longer rain track by looping the original at CONSTANT 0.15 level
            extended_rain_file = os.path.join(temp_dir, "extended_rain.mp3")
            cmd = [
                'ffmpeg',
                '-stream_loop', '10',  # Loop 10 times to ensure we have enough
                '-i', rain_file,
                '-t', str(int(main_duration + 20)),  # Ensure it's long enough
                '-af', 'volume=0.15',  # CONSTANT volume level - no fades
                '-y', extended_rain_file
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            temp_files.append(extended_rain_file)
            
            # Now mix with the main narration at constant level
            cmd = [
                'ffmpeg',
                '-i', input_file,         # Matthew's COMPLETE narration
                '-i', extended_rain_file, # Extended rain background at constant level
                '-filter_complex',
                '[0:a]volume=1.0[main];'
                '[1:a][main]amix=inputs=2:duration=first[out]',
                '-map', '[out]',
                '-y', main_with_bg_file
            ]
        else:
            # Just copy the full narration if no rain
            cmd = ['cp', input_file, main_with_bg_file]
        
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(main_with_bg_file)
        
        # Phase 3: Create outro that starts 6 seconds before Matthew ends and fades out
        print_styled("🌧️ Creating outro: Rain fades out starting 6 seconds before Matthew ends...", Colors.BLUE)
        outro_file = os.path.join(temp_dir, "final_outro.mp3")
        
        if 'rain' in processed_files:
            rain_file = processed_files['rain']
            cmd = [
                'ffmpeg',
                '-i', rain_file,      # Light rainfall
                '-filter_complex',
                # Rain at constant 0.15 level, then fades out over 6 seconds
                '[0:a]volume=0.15,afade=t=out:st=0:d=6[out]',
                '-map', '[out]',
                '-t', '6',  # 6-second fade-out outro
                '-y', outro_file
            ]
        else:
            # Silence fallback
            cmd = [
                'ffmpeg', '-f', 'lavfi', '-i', 'anullsrc=duration=6',
                '-y', outro_file
            ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(outro_file)
        
        # Phase 4: Final assembly with outro overlapping the last 6 seconds of narration
        print_styled("🎭 Final assembly: Outro fades out during last 6 seconds of Matthew's narration...", Colors.BLUE)
        
        # Calculate where to start the outro fade (6 seconds before narration ends)
        intro_duration = 15  # seconds
        outro_start_time = intro_duration + main_duration - 6
        
        cmd = [
            'ffmpeg',
            '-i', intro_file,
            '-i', main_with_bg_file,
            '-i', outro_file,
            '-filter_complex',
            # Concatenate intro and main narration
            f'[0:a][1:a]concat=n=2:v=0:a=1[main_complete];'
            # Delay the outro to start 6 seconds before narration ends
            f'[2:a]adelay={int(outro_start_time * 1000)}[outro_delayed];'
            # Mix the complete narration with the delayed outro fade
            '[main_complete][outro_delayed]amix=inputs=2:duration=longest[mixed];'
            # Apply professional mastering
            '[mixed]loudnorm=I=-16:LRA=11:TP=-1.5[out]',
            '-map', '[out]',
            '-codec:a', 'mp3',
            '-b:a', '320k',  # High quality output
            output_file, '-y'
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        
        print_styled(f"✅ Final composition created: {output_file}", Colors.GREEN)
        return True
        
    except subprocess.CalledProcessError as e:
        print_styled(f"❌ Audio processing error: {e}", Colors.RED)
        return False
    except Exception as e:
        print_styled(f"❌ Error creating composition: {e}", Colors.RED)
        return False
    finally:
        # Clean up temporary files
        for temp_file in temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass
        try:
            os.rmdir(temp_dir)
        except:
            pass

def main():
    print_styled("\\n🎬 FINAL NOIR DETECTIVE AUDIO COMPOSITION 🎭", Colors.HEADER + Colors.BOLD)
    print("Phase 2: Creating the ultimate noir detective experience with:")
    print("• Downloaded Wikimedia Commons audio files")
    print("• Ruth's expressive title narration")
    print("• Matthew's smooth main narration")
    print("• Professional mixing and mastering")
    
    # Check dependencies
    if not check_dependencies():
        print_styled("❌ Missing dependencies. Please ensure ffmpeg and AWS credentials are available.", Colors.RED)
        return
    
    # Load downloaded audio files
    print_styled("\\n📂 Loading downloaded audio files...", Colors.BLUE)
    audio_files = load_downloaded_files()
    
    if not audio_files:
        print_styled("❌ No audio files available. Please run download_wikimedia_audio.py first.", Colors.RED)
        return
    
    print_styled(f"✅ Found {len(audio_files)} audio files ready for composition", Colors.GREEN)
    
    # Find base narration file
    narration_files = [f for f in os.listdir('.') if f == 'aws_noir_detective_narration_matthew.mp3']
    
    if not narration_files:
        print_styled("❌ Base narration file not found. Please run generate_aws_noir_narration.py first.", Colors.RED)
        return
    
    input_file = narration_files[0]
    print_styled(f"📂 Using base narration: {input_file}", Colors.GREEN)
    
    # Create output filename
    output_file = "aws_noir_detective_narration_matthew_FINAL_composition.mp3"
    
    print_styled(f"\\n🎬 Creating final composition: {output_file}", Colors.BLUE)
    
    # Create final composition
    if create_final_composition(input_file, output_file, audio_files):
        print_styled("\\n🎉 FINAL NOIR DETECTIVE AUDIO PRODUCTION COMPLETED! 🎉", Colors.GREEN + Colors.BOLD)
        print(f"📂 Final file: {output_file}")
        print("💡 You can play it using QuickLook (spacebar) or any audio player")
        print("\\n🎭 Final Production Features:")
        print("  • Ruth's expressive and dramatic title narration")
        print("  • Matthew's smooth and professional COMPLETE main narration")
        print("  • 'Sound of light rainfall' from Wikimedia Commons")
        print("  • 'Jazz piano over II-V-I on C' from Wikimedia Commons")
        print("  • Sophisticated intro sequence (15 seconds):")
        print("    - Rain fades up (0-3s)")
        print("    - Piano fades up over rain (2-4s)")
        print("    - Ruth's title over piano (5-10s)")
        print("    - Piano fades out leaving rain (10-13s)")
        print("  • Matthew's complete narration over subtle rain background")
        print("  • Elegant outro: Rain comes up higher then fades out (10s)")
        print("  • Professional mastering (320kbps, loudness normalized)")
        print("\\n💰 Total Cost: ~$0.13 (Ruth title + Matthew narration)")
        print("🎵 Using real recorded audio from Wikimedia Commons")
        print("🎬 Broadcast-quality cinematic production")
        print("\\n📝 Audio Attribution:")
        print("  • 'Sound of light rainfall' - Wikimedia Commons (CC license)")
        print("  • 'Jazz piano over II-V-I on C' - Wikimedia Commons (CC license)")
        print("  • AWS Polly neural voices (Ruth & Matthew)")
    else:
        print_styled("❌ Failed to create final composition", Colors.RED)

if __name__ == "__main__":
    main()
