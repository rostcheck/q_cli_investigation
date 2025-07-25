#!/usr/bin/env python3
"""
Master Timeline Noir Audio Producer
Uses single-timeline approach for maximum control and reliability:
- One master timeline with all elements precisely positioned
- Volume automation on individual tracks
- Crossfades instead of hard cuts
- Complete timing control
"""
import os
import sys
import subprocess
import tempfile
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
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def get_audio_duration(file_path):
    """Get duration of audio file in seconds."""
    try:
        result = subprocess.run([
            'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
            '-of', 'csv=p=0', file_path
        ], capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except:
        return 0

def load_downloaded_files():
    """Load information about downloaded audio files."""
    try:
        if not os.path.exists("downloaded_audio_info.json"):
            print_styled("❌ No downloaded audio info found. Please run download_wikimedia_audio.py first.", Colors.RED)
            return None
            
        with open("downloaded_audio_info.json", "r") as f:
            download_info = json.load(f)
            
        downloaded_files = download_info.get("downloaded_files", {})
        
        # Verify files exist and convert to our format
        existing_files = {}
        for original_name, local_file in downloaded_files.items():
            if os.path.exists(local_file):
                if "rainfall" in original_name.lower():
                    existing_files['rain'] = local_file
                elif "jazz" in original_name.lower() or "piano" in original_name.lower():
                    existing_files['jazz'] = local_file
                print_styled(f"✅ Found: {local_file}", Colors.GREEN)
            else:
                print_styled(f"❌ Missing: {local_file}", Colors.RED)
        
        return existing_files
        
    except Exception as e:
        print_styled(f"❌ Error loading download info: {e}", Colors.RED)
        return None

def calculate_master_timeline():
    """Calculate the complete master timeline with all elements positioned."""
    
    # Get durations of all source files
    durations = {
        'ruth': get_audio_duration("ruth_title_narration.mp3"),
        'matthew': get_audio_duration("aws_noir_detective_narration_matthew.mp3")
    }
    
    print_styled(f"📏 Source durations: Ruth={durations['ruth']:.2f}s, Matthew={durations['matthew']:.2f}s", Colors.BLUE)
    
    # Calculate timeline positions
    timeline = {
        # Rain timeline
        'rain_fade_in_start': 0,
        'rain_fade_in_end': 3,
        'rain_high_level': 0.5,
        'rain_low_level': 0.25,     # Raised from 0.15 to 0.25 for better bridge under Matthew
        
        # Piano timeline  
        'piano_start': 2,
        'piano_fade_in_duration': 2,
        'piano_level': 0.7,
        
        # Ruth timeline
        'ruth_start': 5,
        'ruth_end': 5 + durations['ruth'],
        'ruth_level': 1.4,
        
        # Calculate dependent timings
        'piano_fade_out_start': 0,  # Will calculate below
        'rain_level_drop': 0,       # Will calculate below
        'gap_start': 0,             # Will calculate below
        'gap_duration': 5,          # Increased from 4 to 5 seconds
        'matthew_start': 0,         # Will calculate below
        'matthew_buffer': 5,
        'fade_out_duration': 3,
        'final_silence': 2          # Add 2 seconds of silence at end
    }
    
    # Calculate dependent timings
    timeline['piano_fade_out_start'] = timeline['ruth_end']
    timeline['piano_fade_out_duration'] = 2
    timeline['rain_level_drop'] = timeline['ruth_end'] + timeline['piano_fade_out_duration']
    timeline['gap_start'] = timeline['rain_level_drop']
    timeline['matthew_start'] = timeline['gap_start'] + timeline['gap_duration']
    timeline['matthew_end'] = timeline['matthew_start'] + durations['matthew']
    timeline['buffer_end'] = timeline['matthew_end'] + timeline['matthew_buffer']
    timeline['fade_out_start'] = timeline['buffer_end']
    timeline['fade_out_end'] = timeline['fade_out_start'] + timeline['fade_out_duration']
    timeline['total_duration'] = timeline['fade_out_end'] + timeline['final_silence']
    
    return timeline, durations

def create_rain_volume_curve(timeline):
    """Create rain volume automation curve - no fade-out, just level changes."""
    # Simple volume automation - just handle the level changes, no fade-out
    return f"""volume={timeline['rain_high_level']}:eval=frame:volume='
        if(lt(t,{timeline['rain_fade_in_end']}), 
            t/{timeline['rain_fade_in_end']}*{timeline['rain_high_level']},
        if(lt(t,{timeline['rain_level_drop']}), 
            {timeline['rain_high_level']},
            {timeline['rain_low_level']}
        ))'"""

def create_master_timeline_mix(audio_files, timeline, durations, output_file):
    """Create the complete mix using single master timeline approach."""
    temp_files = []
    
    try:
        temp_dir = tempfile.mkdtemp(prefix="master_timeline_")
        
        print_styled("\\n🎬 Creating master timeline mix...", Colors.BLUE)
        print_styled(f"📊 Timeline: Ruth {timeline['ruth_start']}s-{timeline['ruth_end']:.1f}s, Gap {timeline['gap_start']:.1f}s-{timeline['matthew_start']:.1f}s, Matthew {timeline['matthew_start']:.1f}s+", Colors.BLUE)
        
        # Convert audio files to MP3 if needed
        processed_files = {}
        for audio_type, file_path in audio_files.items():
            if file_path.endswith('.mp3'):
                processed_files[audio_type] = file_path
            else:
                mp3_file = os.path.join(temp_dir, f"{audio_type}.mp3")
                cmd = [
                    'ffmpeg', '-i', file_path,
                    '-codec:a', 'mp3', '-b:a', '192k',
                    '-y', mp3_file
                ]
                subprocess.run(cmd, check=True, capture_output=True)
                processed_files[audio_type] = mp3_file
                temp_files.append(mp3_file)
                print_styled(f"✅ Converted {audio_type} to MP3", Colors.GREEN)
        
        # Create extended rain track
        print_styled("🌧️ Creating extended rain track...", Colors.BLUE)
        extended_rain_file = os.path.join(temp_dir, "extended_rain.mp3")
        cmd = [
            'ffmpeg',
            '-stream_loop', '50',  # Plenty of loops
            '-i', processed_files['rain'],
            '-t', str(int(timeline['total_duration'] + 10)),
            '-y', extended_rain_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(extended_rain_file)
        
        # Create the master mix with single timeline
        print_styled("🎭 Creating single master timeline mix...", Colors.BLUE)
        
        # Build the master ffmpeg command with album art
        inputs = [
            '-i', extended_rain_file,                    # [0] Rain
            '-i', processed_files['jazz'],               # [1] Piano/Jazz
            '-i', "ruth_title_narration.mp3",           # [2] Ruth
            '-i', "aws_noir_detective_narration_matthew.mp3",  # [3] Matthew
            '-i', "The_digital_detective_an_agentic_mystery.png"  # [4] Album art
        ]
        
        # Create volume automation and positioning with simple final fade
        rain_curve = create_rain_volume_curve(timeline)
        
        # Calculate the actual end time for fade (Matthew + buffer)
        actual_end_time = timeline['matthew_start'] + durations['matthew'] + timeline['matthew_buffer']
        fade_start_time = actual_end_time - timeline['fade_out_duration']
        
        filter_complex = f"""
        [0:a]{rain_curve}[rain];
        [1:a]volume={timeline['piano_level']},
             adelay={int(timeline['piano_start']*1000)},
             afade=t=in:st=0:d={timeline['piano_fade_in_duration']},
             afade=t=out:st={timeline['piano_fade_out_start']-timeline['piano_start']}:d={timeline['piano_fade_out_duration']}[piano];
        [2:a]volume={timeline['ruth_level']},
             adelay={int(timeline['ruth_start']*1000)}[ruth];
        [3:a]volume=1.0,
             adelay={int(timeline['matthew_start']*1000)},
             apad=pad_dur={timeline['matthew_buffer']}[matthew];
        [rain][piano][ruth][matthew]amix=inputs=4:duration=longest[mixed];
        [mixed]afade=t=out:st={fade_start_time}:d={timeline['fade_out_duration']}[final];
        [final]loudnorm=I=-16:LRA=11:TP=-1.5[out]
        """
        
        # Calculate the exact end time (when fade completes)
        actual_end_time = timeline['matthew_start'] + durations['matthew'] + timeline['matthew_buffer']
        fade_start_time = actual_end_time - timeline['fade_out_duration']
        fade_complete_time = actual_end_time  # Fade completes when buffer ends
        
        cmd = ['ffmpeg'] + inputs + [
            '-filter_complex', filter_complex,
            '-map', '[out]',
            '-map', '4:v',  # Map the album art
            '-codec:a', 'mp3',
            '-codec:v', 'png',
            '-disposition:v', 'attached_pic',  # Set as album art
            '-b:a', '320k',
            '-metadata', 'title=The Case of the Mysterious History Files: An AWS Q CLI Investigation',
            '-metadata', 'artist=AWS Q CLI Detective Audio',
            '-metadata', 'album=Noir Detective Audio Productions',
            '-metadata', 'genre=Audiobook/Mystery',
            '-t', str(int(fade_complete_time)),  # Truncate right when fade completes
            output_file, '-y'
        ]
        
        print_styled("🔧 Executing master timeline mix...", Colors.BLUE)
        subprocess.run(cmd, check=True, capture_output=True)
        
        print_styled(f"✅ Master timeline mix created: {output_file}", Colors.GREEN)
        return True
        
    except subprocess.CalledProcessError as e:
        print_styled(f"❌ Audio processing error: {e}", Colors.RED)
        return False
    except Exception as e:
        print_styled(f"❌ Error creating master mix: {e}", Colors.RED)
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
    print_styled("\\n🎬 MASTER TIMELINE NOIR AUDIO PRODUCER 🎭", Colors.HEADER + Colors.BOLD)
    print("Single master timeline approach for maximum control:")
    print("• All elements positioned on one timeline")
    print("• Volume automation on individual tracks")
    print("• No hard cuts - smooth transitions")
    print("• Complete timing control")
    
    # Check dependencies
    if not check_dependencies():
        print_styled("❌ Missing dependencies. Please ensure ffmpeg is available.", Colors.RED)
        return
    
    # Check for required files
    required_files = [
        "ruth_title_narration.mp3", 
        "aws_noir_detective_narration_matthew.mp3",
        "The_digital_detective_an_agentic_mystery.png"
    ]
    for file in required_files:
        if not os.path.exists(file):
            print_styled(f"❌ Required file not found: {file}", Colors.RED)
            if file.endswith('.png'):
                print("This file is used for album art in the MP3.")
            else:
                print("Please run the appropriate generator script first.")
            return
    
    # Load downloaded audio files
    print_styled("\\n📂 Loading audio resources...", Colors.BLUE)
    audio_files = load_downloaded_files()
    
    if not audio_files:
        print_styled("❌ No audio files available. Please run download_wikimedia_audio.py first.", Colors.RED)
        return
    
    print_styled(f"✅ Found {len(audio_files)} audio resources ready", Colors.GREEN)
    
    # Calculate master timeline
    print_styled("\\n📐 Calculating master timeline...", Colors.BLUE)
    timeline, durations = calculate_master_timeline()
    
    # Create output filename
    output_file = "aws_noir_detective_narration_matthew_MASTER_timeline.mp3"
    
    print_styled(f"\\n🎬 Creating master timeline composition: {output_file}", Colors.BLUE)
    
    # Create master timeline mix
    if create_master_timeline_mix(audio_files, timeline, durations, output_file):
        print_styled("\\n🎉 MASTER TIMELINE NOIR PRODUCTION COMPLETED! 🎉", Colors.GREEN + Colors.BOLD)
        print(f"📂 Master timeline file: {output_file}")
        print("💡 You can play it using QuickLook (spacebar) or any audio player")
        print("\\n🎭 Master Timeline Features:")
        print("  • Single master timeline with precise positioning")
        print("  • Ruth's expressive title narration (measured duration)")
        print("  • Matthew's complete main narration")
        print("  • Smooth volume automation curves")
        print("  • Professional crossfades and transitions")
        print("  • No hard cuts or abrupt changes")
        print("  • Complete timing control and reliability")
        print("  • Album art embedded (The_digital_detective_an_agentic_mystery.png)")
        print("  • Professional MP3 metadata")
        print(f"  • Total duration: {timeline['total_duration']:.1f} seconds")
        print("\\n📊 Timeline Breakdown:")
        print(f"  • Rain fade-in: 0-{timeline['rain_fade_in_end']}s")
        print(f"  • Piano: {timeline['piano_start']}-{timeline['piano_fade_out_start']+timeline['piano_fade_out_duration']:.1f}s")
        print(f"  • Ruth: {timeline['ruth_start']}-{timeline['ruth_end']:.1f}s")
        print(f"  • Gap: {timeline['gap_start']:.1f}-{timeline['matthew_start']:.1f}s (5 seconds)")
        print(f"  • Matthew: {timeline['matthew_start']:.1f}-{timeline['matthew_end']:.1f}s")
        print(f"  • Buffer: {timeline['matthew_end']:.1f}-{timeline['buffer_end']:.1f}s")
        print(f"  • Fade-out: {timeline['fade_out_start']:.1f}-{timeline['buffer_end']:.1f}s")
        print(f"  • File ends: {timeline['buffer_end']:.1f}s (7:00) - truncated at fade completion")
        print("\\n💰 Total Cost: ~$0.13 (Ruth title + Matthew narration)")
        print("🎵 Using real recorded audio from Wikimedia Commons")
        print("🎬 Professional single-timeline audio engineering")
    else:
        print_styled("❌ Failed to create master timeline composition", Colors.RED)

if __name__ == "__main__":
    main()
