#!/usr/bin/env python3
"""
Professional Noir Detective Audio Producer (Simplified)
Creates professional noir detective narration with:
- Title narration with different voice
- Professional fading and mixing
- Background atmosphere that fades in/out
"""
import os
import sys
import subprocess
import tempfile
import boto3
from botocore.exceptions import ClientError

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

def generate_title_narration(title_text, voice_id="Ruth", output_file="title_narration.mp3"):
    """Generate title narration using a different AWS Polly voice."""
    try:
        polly_client = boto3.client('polly', region_name='us-east-1')
        
        # Use simple text for neural voices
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

def create_atmosphere_track(audio_type, output_file, duration=10):
    """Create atmosphere audio using ffmpeg."""
    try:
        if audio_type == "rain":
            # High-quality rain sound
            cmd = [
                'ffmpeg', '-f', 'lavfi', '-i', 
                f'anoisesrc=duration={duration}:color=brown:seed=42:sample_rate=44100',
                '-af', 'highpass=f=300,lowpass=f=3000,volume=0.5,tremolo=f=0.1:d=0.9',
                '-y', output_file
            ]
        elif audio_type == "jazz":
            # Rich jazz chord with multiple harmonics
            cmd = [
                'ffmpeg', '-f', 'lavfi', '-i',
                f'sine=frequency=110:duration={duration}',  # A2
                '-f', 'lavfi', '-i',
                f'sine=frequency=220:duration={duration}',  # A3
                '-f', 'lavfi', '-i',
                f'sine=frequency=261.63:duration={duration}',  # C4
                '-f', 'lavfi', '-i', 
                f'sine=frequency=329.63:duration={duration}',  # E4
                '-f', 'lavfi', '-i',
                f'sine=frequency=392:duration={duration}',  # G4
                '-filter_complex',
                '[0:a][1:a][2:a][3:a][4:a]amix=inputs=5:duration=longest:weights=0.4 0.3 0.25 0.2 0.15[out]',
                '-map', '[out]',
                '-af', 'volume=0.4,lowpass=f=2000',
                '-y', output_file
            ]
        elif audio_type == "city":
            # Urban ambience
            cmd = [
                'ffmpeg', '-f', 'lavfi', '-i',
                f'anoisesrc=duration={duration}:color=pink:seed=123:sample_rate=44100',
                '-af', 'highpass=f=80,lowpass=f=1200,volume=0.3,tremolo=f=0.05:d=0.8',
                '-y', output_file
            ]
        else:
            return False
            
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False

def select_title_voice():
    """Let user select voice for title narration."""
    voices = {
        "Ruth": "Female, American, expressive and dramatic",
        "Stephen": "Male, American, deep and authoritative",
        "Kevin": "Male, American, conversational and warm",
        "Joanna": "Female, American, warm and professional",
        "Salli": "Female, American, clear and authoritative", 
        "Kendra": "Female, American, confident and strong"
    }
    
    print_styled("\\n🎤 Select voice for title narration:", Colors.BLUE)
    for i, (voice_id, description) in enumerate(voices.items(), 1):
        print(f"{i}. {voice_id} - {description}")
    
    print("\\nSelect a voice (1-6):")
    choice = input("> ").strip()
    
    try:
        index = int(choice) - 1
        voice_ids = list(voices.keys())
        if 0 <= index < len(voice_ids):
            selected_voice = voice_ids[index]
            print_styled(f"Selected: {selected_voice}", Colors.GREEN)
            return selected_voice
        else:
            print_styled("Invalid selection. Using Ruth.", Colors.YELLOW)
            return "Ruth"
    except ValueError:
        print_styled("Invalid input. Using Ruth.", Colors.YELLOW)
        return "Ruth"

def select_atmosphere_style():
    """Let user select atmosphere style."""
    styles = {
        "rainy_noir": {
            "name": "Rainy Night Noir",
            "description": "Rain background that fades under narration",
            "background": "rain"
        },
        "jazz_club": {
            "name": "Jazz Club Mystery", 
            "description": "Jazz background with sophisticated mixing",
            "background": "jazz"
        },
        "urban_detective": {
            "name": "Urban Detective",
            "description": "City ambience for metropolitan mystery",
            "background": "city"
        }
    }
    
    print_styled("\\n🎭 Select atmosphere style:", Colors.BLUE)
    for i, (key, style) in enumerate(styles.items(), 1):
        print(f"{i}. {style['name']} - {style['description']}")
    
    print("\\nSelect a style (1-3):")
    choice = input("> ").strip()
    
    try:
        index = int(choice) - 1
        style_keys = list(styles.keys())
        if 0 <= index < len(style_keys):
            selected_key = style_keys[index]
            selected_style = styles[selected_key]
            print_styled(f"Selected: {selected_style['name']}", Colors.GREEN)
            return selected_style
        else:
            print_styled("Invalid selection. Using Rainy Night Noir.", Colors.YELLOW)
            return styles["rainy_noir"]
    except ValueError:
        print_styled("Invalid input. Using Rainy Night Noir.", Colors.YELLOW)
        return styles["rainy_noir"]

def create_professional_composition(input_file, output_file, title_voice, atmosphere_style):
    """Create professional composition with title, fading background, and narration."""
    temp_files = []
    
    try:
        temp_dir = tempfile.mkdtemp(prefix="professional_noir_")
        
        # Generate title narration
        print_styled("\\n🎤 Generating title narration...", Colors.BLUE)
        title_file = os.path.join(temp_dir, "title_narration.mp3")
        title_text = "The Case of the Mysterious History Files: An AWS Q CLI Investigation"
        
        if not generate_title_narration(title_text, title_voice, title_file):
            return False
        temp_files.append(title_file)
        
        # Create background atmosphere
        print_styled("🎵 Creating background atmosphere...", Colors.BLUE)
        bg_type = atmosphere_style["background"]
        
        # Create intro background (8 seconds)
        intro_bg_file = os.path.join(temp_dir, f"intro_{bg_type}.mp3")
        if not create_atmosphere_track(bg_type, intro_bg_file, duration=8):
            return False
        temp_files.append(intro_bg_file)
        
        # Create long background for narration (get duration of main narration)
        try:
            result = subprocess.run([
                'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                '-of', 'csv=p=0', input_file
            ], capture_output=True, text=True, check=True)
            main_duration = float(result.stdout.strip())
        except:
            main_duration = 120  # fallback to 2 minutes
        
        narration_bg_file = os.path.join(temp_dir, f"narration_{bg_type}.mp3")
        if not create_atmosphere_track(bg_type, narration_bg_file, duration=int(main_duration + 10)):
            return False
        temp_files.append(narration_bg_file)
        
        # Create outro background (6 seconds)
        outro_bg_file = os.path.join(temp_dir, f"outro_{bg_type}.mp3")
        if not create_atmosphere_track(bg_type, outro_bg_file, duration=6):
            return False
        temp_files.append(outro_bg_file)
        
        # Create sophisticated composition with professional fading
        print_styled("🎬 Creating professional composition with fading...", Colors.BLUE)
        
        # Step 1: Create intro (title over background with rain fade-up)
        intro_file = os.path.join(temp_dir, "intro_composition.mp3")
        cmd = [
            'ffmpeg',
            '-i', intro_bg_file,  # Background
            '-i', title_file,     # Title narration
            '-filter_complex',
            '[0:a]volume=0.6,afade=t=in:st=0:d=3,afade=t=out:st=6:d=2[bg];'  # Background fades IN for 3 seconds, then fades out
            '[1:a]volume=1.0,adelay=2s[title];'          # Title starts after 2 seconds (after rain fade-up)
            '[bg][title]amix=inputs=2:duration=longest[out]',
            '-map', '[out]',
            '-t', '8',
            '-y', intro_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(intro_file)
        
        # Step 2: Create main narration with subtle background
        main_with_bg_file = os.path.join(temp_dir, "main_with_background.mp3")
        cmd = [
            'ffmpeg',
            '-i', input_file,        # Main narration
            '-i', narration_bg_file, # Background atmosphere
            '-filter_complex',
            '[0:a]volume=1.0[main];'                     # Main narration at full volume
            '[1:a]volume=0.15,afade=t=in:st=0:d=3,afade=t=out:st=' + str(int(main_duration-3)) + ':d=3[bg];'  # Subtle background with fades
            '[main][bg]amix=inputs=2:duration=shortest[out]',
            '-map', '[out]',
            '-y', main_with_bg_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(main_with_bg_file)
        
        # Step 3: Create outro
        outro_file = os.path.join(temp_dir, "outro_composition.mp3")
        cmd = [
            'ffmpeg',
            '-i', outro_bg_file,
            '-af', 'volume=0.5,afade=t=in:st=0:d=2,afade=t=out:st=4:d=2',
            '-t', '6',
            '-y', outro_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        temp_files.append(outro_file)
        
        # Step 4: Combine all parts
        print_styled("🎭 Final assembly...", Colors.BLUE)
        cmd = [
            'ffmpeg',
            '-i', intro_file,
            '-i', main_with_bg_file,
            '-i', outro_file,
            '-filter_complex',
            '[0:a][1:a][2:a]concat=n=3:v=0:a=1[out]',
            '-map', '[out]',
            '-codec:a', 'mp3',
            '-b:a', '192k',
            output_file, '-y'
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        
        print_styled(f"✅ Professional composition created: {output_file}", Colors.GREEN)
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
    print_styled("\\n🎬 PROFESSIONAL NOIR DETECTIVE AUDIO PRODUCER 🎭", Colors.HEADER + Colors.BOLD)
    print("Create cinematic noir detective narration with:")
    print("• Title narration with different voice")
    print("• Professional fading and mixing")
    print("• Background atmosphere that fades under narration")
    
    # Check dependencies
    if not check_dependencies():
        print_styled("❌ Missing dependencies. Please ensure ffmpeg and AWS credentials are available.", Colors.RED)
        return
    
    # Find available narration files
    narration_files = [f for f in os.listdir('.') if f.startswith('aws_noir_detective_narration_') and f.endswith('.mp3') and 'with_' not in f and 'professional' not in f]
    
    if not narration_files:
        print_styled("❌ No base narration files found. Please run generate_aws_noir_narration.py first.", Colors.RED)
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
    
    # Select title voice and atmosphere style
    title_voice = select_title_voice()
    atmosphere_style = select_atmosphere_style()
    
    # Create output filename
    base_name = input_file.replace('.mp3', '')
    style_name = atmosphere_style['name'].lower().replace(' ', '_')
    output_file = f"{base_name}_professional_{style_name}.mp3"
    
    print_styled(f"\\n🎬 Creating professional version: {output_file}", Colors.BLUE)
    
    # Create professional composition
    if create_professional_composition(input_file, output_file, title_voice, atmosphere_style):
        print_styled("\\n🎉 Professional noir production completed!", Colors.GREEN + Colors.BOLD)
        print(f"📂 Professional file: {output_file}")
        print("💡 You can play it using QuickLook (spacebar) or any audio player")
        print("🎭 Features:")
        print(f"  • Title narration by {title_voice}")
        print(f"  • {atmosphere_style['name']} atmosphere")
        print("  • Professional fading and mixing")
        print("  • Background that fades under main narration")
    else:
        print_styled("❌ Failed to create professional composition", Colors.RED)

if __name__ == "__main__":
    main()
