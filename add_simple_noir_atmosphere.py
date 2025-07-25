#!/usr/bin/env python3
"""
Simple Noir Detective Audio Atmosphere Enhancer
Creates basic noir atmosphere using ffmpeg-generated sounds and simple compositions
"""
import os
import sys
import subprocess
import tempfile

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

def check_ffmpeg():
    """Check if ffmpeg is available for audio processing."""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def create_rain_sound(output_file, duration=10):
    """Create a simple rain sound using ffmpeg noise generation."""
    try:
        cmd = [
            'ffmpeg', '-f', 'lavfi', '-i', 
            f'anoisesrc=duration={duration}:color=brown:seed=42:sample_rate=44100',
            '-af', 'highpass=f=300,lowpass=f=3000,volume=0.3',
            '-y', output_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False

def create_jazz_chord(output_file, duration=5):
    """Create a simple jazz chord using ffmpeg tone generation."""
    try:
        # Create a simple minor 7th chord (Am7: A, C, E, G)
        cmd = [
            'ffmpeg', '-f', 'lavfi', '-i',
            f'sine=frequency=220:duration={duration}',  # A
            '-f', 'lavfi', '-i',
            f'sine=frequency=261.63:duration={duration}',  # C
            '-f', 'lavfi', '-i', 
            f'sine=frequency=329.63:duration={duration}',  # E
            '-f', 'lavfi', '-i',
            f'sine=frequency=392:duration={duration}',  # G
            '-filter_complex',
            '[0:a][1:a][2:a][3:a]amix=inputs=4:duration=longest:weights=0.25 0.2 0.15 0.1[out]',
            '-map', '[out]',
            '-af', 'volume=0.4,fade=in:st=0:d=1,fade=out:st=4:d=1',
            '-y', output_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False

def create_city_ambience(output_file, duration=8):
    """Create simple city ambience using filtered noise."""
    try:
        cmd = [
            'ffmpeg', '-f', 'lavfi', '-i',
            f'anoisesrc=duration={duration}:color=pink:seed=123:sample_rate=44100',
            '-af', 'highpass=f=100,lowpass=f=1000,volume=0.2',
            '-y', output_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False

def get_atmosphere_options():
    """Define atmosphere options with generated sounds."""
    return {
        "jazz_intro": {
            "name": "Jazz Intro Only",
            "description": "Simple jazz chord introduction",
            "intro": ["jazz"],
            "outro": []
        },
        "rain_atmosphere": {
            "name": "Rainy Night",
            "description": "Rain sounds for moody atmosphere",
            "intro": ["rain"],
            "outro": ["rain"]
        },
        "city_noir": {
            "name": "Urban Noir",
            "description": "City ambience with jazz",
            "intro": ["city"],
            "outro": ["jazz"]
        },
        "full_atmosphere": {
            "name": "Complete Noir",
            "description": "Rain intro, jazz outro",
            "intro": ["rain"],
            "outro": ["jazz"]
        }
    }

def select_atmosphere():
    """Let user select atmosphere combination."""
    options = get_atmosphere_options()
    
    print_styled("\\n🎭 Available Noir Atmosphere Options:", Colors.BLUE)
    for i, (key, option) in enumerate(options.items(), 1):
        print(f"{i}. {option['name']} - {option['description']}")
    
    print("\\nSelect an atmosphere option (1-4):")
    choice = input("> ").strip()
    
    try:
        index = int(choice) - 1
        option_keys = list(options.keys())
        if 0 <= index < len(option_keys):
            selected_key = option_keys[index]
            selected_option = options[selected_key]
            print_styled(f"Selected: {selected_option['name']}", Colors.GREEN)
            return selected_option
        else:
            print_styled("Invalid selection. Using Jazz Intro Only.", Colors.YELLOW)
            return options["jazz_intro"]
    except ValueError:
        print_styled("Invalid input. Using Jazz Intro Only.", Colors.YELLOW)
        return options["jazz_intro"]

def create_atmosphere_track(sound_type, output_file, duration=5):
    """Create a specific atmosphere track."""
    if sound_type == "rain":
        return create_rain_sound(output_file, duration)
    elif sound_type == "jazz":
        return create_jazz_chord(output_file, duration)
    elif sound_type == "city":
        return create_city_ambience(output_file, duration)
    return False

def create_enhanced_narration(input_file, output_file, atmosphere_option):
    """Create enhanced narration with generated atmosphere audio."""
    if not check_ffmpeg():
        print_styled("❌ ffmpeg is required for audio processing.", Colors.RED)
        return False
    
    temp_files = []
    
    try:
        # Create temporary directory for audio files
        temp_dir = tempfile.mkdtemp(prefix="noir_audio_")
        
        # Generate required audio files
        intro_files = []
        outro_files = []
        
        print_styled("\\n🎵 Generating atmosphere audio...", Colors.BLUE)
        
        for i, sound_type in enumerate(atmosphere_option["intro"]):
            temp_file = os.path.join(temp_dir, f"intro_{sound_type}_{i}.wav")
            if create_atmosphere_track(sound_type, temp_file, duration=5):
                intro_files.append(temp_file)
                temp_files.append(temp_file)
                print(f"✅ Created {sound_type} intro")
            else:
                print(f"❌ Failed to create {sound_type} intro")
        
        for i, sound_type in enumerate(atmosphere_option["outro"]):
            temp_file = os.path.join(temp_dir, f"outro_{sound_type}_{i}.wav")
            if create_atmosphere_track(sound_type, temp_file, duration=5):
                outro_files.append(temp_file)
                temp_files.append(temp_file)
                print(f"✅ Created {sound_type} outro")
            else:
                print(f"❌ Failed to create {sound_type} outro")
        
        if not intro_files and not outro_files:
            print_styled("❌ No atmosphere tracks created successfully", Colors.RED)
            return False
        
        # Create final composition
        print_styled("\\n🎬 Creating final enhanced narration...", Colors.BLUE)
        
        # Build ffmpeg command for final composition
        inputs = []
        filter_parts = []
        input_count = 0
        
        # Add intro if available
        if intro_files:
            for intro_file in intro_files:
                inputs.extend(['-i', intro_file])
                input_count += 1
        
        # Add main narration
        inputs.extend(['-i', input_file])
        main_input_index = input_count
        input_count += 1
        
        # Add outro if available
        if outro_files:
            for outro_file in outro_files:
                inputs.extend(['-i', outro_file])
                input_count += 1
        
        # Create filter complex for concatenation
        concat_inputs = []
        
        # Add intro inputs
        for i in range(len(intro_files)):
            concat_inputs.append(f"[{i}:a]")
        
        # Add main narration
        concat_inputs.append(f"[{main_input_index}:a]")
        
        # Add outro inputs
        for i in range(len(outro_files)):
            outro_index = main_input_index + 1 + i
            concat_inputs.append(f"[{outro_index}:a]")
        
        filter_complex = f"{''.join(concat_inputs)}concat=n={len(concat_inputs)}:v=0:a=1[out]"
        
        # Execute ffmpeg command
        cmd = ['ffmpeg'] + inputs + [
            '-filter_complex', filter_complex,
            '-map', '[out]',
            '-codec:a', 'mp3',
            '-b:a', '192k',
            output_file, '-y'
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        
        print_styled(f"✅ Enhanced narration created: {output_file}", Colors.GREEN)
        return True
        
    except subprocess.CalledProcessError as e:
        print_styled(f"❌ Audio processing error: {e}", Colors.RED)
        return False
    except Exception as e:
        print_styled(f"❌ Error creating enhanced narration: {e}", Colors.RED)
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
    print_styled("\\n🎭 SIMPLE NOIR DETECTIVE ATMOSPHERE ENHANCER 🎵", Colors.HEADER + Colors.BOLD)
    print("Add generated atmospheric sounds to your noir detective narration")
    
    # Find available narration files
    narration_files = [f for f in os.listdir('.') if f.startswith('aws_noir_detective_narration_') and f.endswith('.mp3')]
    
    if not narration_files:
        print_styled("❌ No narration files found. Please run generate_aws_noir_narration.py first.", Colors.RED)
        return
    
    print_styled("\\n📂 Available narration files:", Colors.BLUE)
    for i, file in enumerate(narration_files, 1):
        print(f"{i}. {file}")
    
    print("\\nSelect a narration file to enhance:")
    choice = input("> ").strip()
    
    try:
        index = int(choice) - 1
        if 0 <= index < len(narration_files):
            input_file = narration_files[index]
        else:
            print_styled("Invalid selection. Using first file.", Colors.YELLOW)
            input_file = narration_files[0]
    except ValueError:
        print_styled("Invalid input. Using first file.", Colors.YELLOW)
        input_file = narration_files[0]
    
    print_styled(f"Selected: {input_file}", Colors.GREEN)
    
    # Select atmosphere combination
    atmosphere_option = select_atmosphere()
    
    # Create output filename
    base_name = input_file.replace('.mp3', '')
    atmosphere_name = atmosphere_option['name'].lower().replace(' ', '_')
    output_file = f"{base_name}_with_{atmosphere_name}.mp3"
    
    print_styled(f"\\n🎬 Creating enhanced version: {output_file}", Colors.BLUE)
    
    # Create enhanced narration
    if create_enhanced_narration(input_file, output_file, atmosphere_option):
        print_styled("\\n🎉 Atmosphere enhancement completed successfully!", Colors.GREEN + Colors.BOLD)
        print(f"📂 Enhanced file: {output_file}")
        print("💡 You can play it using QuickLook (spacebar) or any audio player")
        print("🎵 All sounds were generated using ffmpeg - no external downloads required!")
    else:
        print_styled("❌ Failed to create enhanced narration", Colors.RED)

if __name__ == "__main__":
    main()
