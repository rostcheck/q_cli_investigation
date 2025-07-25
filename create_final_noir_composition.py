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

def create_final_composition(input_file, output_file, audio_files, ruth_duration):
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
        
        print_styled("\\n🎬 Creating final noir composition with corrected timeline...", Colors.BLUE)
        
        # Calculate timeline based on Ruth's ACTUAL duration
        ruth_start_time = 9  # Ruth starts 9 seconds in
        ruth_end_time = ruth_start_time + ruth_duration  # Ruth ends when she actually finishes
        gap_duration = 4    # 4 seconds between Ruth and Matthew
        matthew_start_time = ruth_end_time + gap_duration  # Matthew starts after the gap
        matthew_buffer = 5  # 5 seconds after Matthew ends
        fade_duration = 3   # 3 seconds for final fade-out
        
        # Calculate total durations
        intro_duration = matthew_start_time  # Intro lasts until Matthew starts
        total_duration = intro_duration + main_duration + matthew_buffer + fade_duration
        fade_start_time = total_duration - fade_duration
        
        print_styled(f"📊 Timeline: Ruth {ruth_start_time}s-{ruth_end_time:.1f}s, Gap {ruth_end_time:.1f}s-{matthew_start_time:.1f}s, Matthew {matthew_start_time:.1f}s+", Colors.BLUE)
        
        # Create one continuous rain track with corrected timeline based on Ruth's actual duration
        print_styled("🌧️ Creating continuous rain track with Ruth's actual timing...", Colors.BLUE)
        continuous_rain_file = os.path.join(temp_dir, "continuous_rain.mp3")
        
        if 'rain' in processed_files:
            rain_file = processed_files['rain']
            cmd = [
                'ffmpeg',
                '-stream_loop', '30',  # More loops for longer duration
                '-i', rain_file,
                '-t', str(int(total_duration + 5)),  # Ensure it's long enough
                '-af', f'''volume=0.5:eval=frame:volume='
                    if(lt(t,3), t/3*0.5,
                    if(lt(t,{ruth_end_time}), 0.5,
                    if(lt(t,{fade_start_time}), 0.15,
                    0.15*(1-(t-{fade_start_time})/{fade_duration})
                    )))'
                ''',
                '-y', continuous_rain_file
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            temp_files.append(continuous_rain_file)
        
        # Create piano track - NO fading during Ruth, fade out AFTER Ruth actually finishes
        print_styled("🎹 Creating piano track - steady during Ruth, fade after she finishes...", Colors.BLUE)
        piano_intro_file = os.path.join(temp_dir, "piano_intro.mp3")
        
        if 'jazz' in processed_files:
            jazz_file = processed_files['jazz']
            piano_fade_start = ruth_end_time  # Start fading when Ruth actually ends
            cmd = [
                'ffmpeg',
                '-i', jazz_file,
                '-af', f'volume=0.7,afade=t=in:st=2:d=2,afade=t=out:st={piano_fade_start}:d=2',
                '-t', str(int(intro_duration)),  # Match actual intro duration
                '-y', piano_intro_file
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            temp_files.append(piano_intro_file)
        
        # Use pre-generated Ruth's title track with proper delay
        print_styled("🎤 Using pre-generated Ruth's title track with proper timing...", Colors.BLUE)
        ruth_intro_file = os.path.join(temp_dir, "ruth_intro.mp3")
        cmd = [
            'ffmpeg',
            '-i', "ruth_title_narration.mp3",  # Use pre-generated file
            '-af', f'volume=1.4,adelay={ruth_start_time}s',  # Ruth starts at calculated time
            '-t', str(int(intro_duration)),  # Match actual intro duration
            '-y', ruth_intro_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(ruth_intro_file)
        
        # Create the complete intro section with proper duration
        print_styled("🎼 Mixing intro: Continuous rain + Piano (steady during Ruth) + Ruth...", Colors.BLUE)
        intro_file = os.path.join(temp_dir, "final_intro.mp3")
        
        if 'jazz' in processed_files:
            cmd = [
                'ffmpeg',
                '-i', continuous_rain_file,
                '-i', piano_intro_file,
                '-i', ruth_intro_file,
                '-filter_complex',
                '[0:a][1:a][2:a]amix=inputs=3:duration=shortest[out]',
                '-map', '[out]',
                '-t', str(int(intro_duration)),  # Use calculated intro duration
                '-y', intro_file
            ]
        else:
            # Rain and Ruth only
            cmd = [
                'ffmpeg',
                '-i', continuous_rain_file,
                '-i', ruth_intro_file,
                '-filter_complex',
                '[0:a][1:a]amix=inputs=2:duration=shortest[out]',
                '-map', '[out]',
                '-t', str(int(intro_duration)),  # Use calculated intro duration
                '-y', intro_file
            ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(intro_file)
        
        # Create main narration section with 5-second buffer after Matthew
        print_styled("🎙️ Creating main section: Matthew + 5-second buffer + continuous rain...", Colors.BLUE)
        main_section_file = os.path.join(temp_dir, "main_section.mp3")
        
        # Extract the main narration portion of the continuous rain (starts after intro)
        main_rain_duration = main_duration + matthew_buffer
        main_rain_file = os.path.join(temp_dir, "main_rain.mp3")
        cmd = [
            'ffmpeg',
            '-i', continuous_rain_file,
            '-ss', str(int(intro_duration)),  # Start after actual intro duration
            '-t', str(int(main_rain_duration)),
            '-y', main_rain_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(main_rain_file)
        
        # Create Matthew with 5-second buffer of silence (gap is already built into timeline)
        matthew_with_buffer_file = os.path.join(temp_dir, "matthew_with_buffer.mp3")
        cmd = [
            'ffmpeg',
            '-i', input_file,
            '-af', f'apad=pad_dur={matthew_buffer}',  # Add 5 seconds of silence after Matthew
            '-y', matthew_with_buffer_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(matthew_with_buffer_file)
        
        # Mix Matthew (with buffer) with the rain portion
        cmd = [
            'ffmpeg',
            '-i', matthew_with_buffer_file,  # Matthew + 5s buffer
            '-i', main_rain_file,            # Rain portion for main section
            '-filter_complex',
            '[0:a]volume=1.0[main];'
            '[1:a][main]amix=inputs=2:duration=first[out]',  # Use first to preserve full Matthew duration
            '-map', '[out]',
            '-y', main_section_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(main_section_file)
        
        # Final assembly: Simply concatenate intro and main (rain fade-out is built into the continuous track)
        print_styled("🎭 Final assembly: Concatenating intro + main with built-in rain fade...", Colors.BLUE)
        
        cmd = [
            'ffmpeg',
            '-i', intro_file,
            '-i', main_section_file,
            '-filter_complex',
            # Simple concatenation - the rain fade is already built into the continuous track
            '[0:a][1:a]concat=n=2:v=0:a=1[mixed];'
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
    
    # Check for pre-generated Ruth title narration
    if not os.path.exists("ruth_title_narration.mp3"):
        print_styled("❌ Ruth title narration not found. Please run generate_ruth_title_narration.py first.", Colors.RED)
        return
    
    # Get Ruth's actual duration
    try:
        result = subprocess.run([
            'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
            '-of', 'csv=p=0', "ruth_title_narration.mp3"
        ], capture_output=True, text=True, check=True)
        ruth_duration = float(result.stdout.strip())
        print_styled(f"📏 Ruth's narration duration: {ruth_duration:.2f} seconds", Colors.GREEN)
    except:
        print_styled("❌ Could not determine Ruth's narration duration", Colors.RED)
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
    if create_final_composition(input_file, output_file, audio_files, ruth_duration):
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
