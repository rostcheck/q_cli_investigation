#!/usr/bin/env python3
"""
Ruth Title Narration Generator
Generates the title narration using Ruth's expressive voice for noir detective production
"""
import os
import sys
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

def generate_ruth_title_narration():
    """Generate Ruth's title narration using AWS Polly."""
    try:
        print_styled("\\n🎤 RUTH TITLE NARRATION GENERATOR 🎭", Colors.HEADER + Colors.BOLD)
        print("Generating title narration with Ruth's expressive and dramatic voice")
        
        # Initialize AWS Polly client
        polly_client = boto3.client('polly', region_name='us-east-1')
        print_styled("✅ AWS Polly client initialized", Colors.GREEN)
        
        # Title text
        title_text = "The Case of the Mysterious History Files: An AWS Q CLI Investigation"
        print_styled(f"\\n📝 Title text: {title_text}", Colors.BLUE)
        
        # Generate narration
        print_styled("\\n🎙️ Generating narration with Ruth's voice...", Colors.BLUE)
        
        response = polly_client.synthesize_speech(
            Text=title_text,
            VoiceId='Ruth',
            OutputFormat='mp3',
            Engine='neural'
        )
        
        # Save to file
        output_file = "ruth_title_narration.mp3"
        with open(output_file, 'wb') as f:
            f.write(response['AudioStream'].read())
        
        print_styled(f"✅ Title narration generated successfully!", Colors.GREEN)
        print(f"📂 Saved to: {output_file}")
        
        # Get file info
        try:
            file_size = os.path.getsize(output_file)
            print(f"📊 File size: {file_size:,} bytes")
        except:
            pass
        
        # Calculate cost (approximate)
        char_count = len(title_text)
        estimated_cost = char_count * 0.000016  # $0.000016 per character for neural voices
        print(f"💰 Estimated cost: ${estimated_cost:.4f} (based on {char_count} characters)")
        
        print_styled("\\n🎉 Ruth's title narration ready for composition!", Colors.GREEN + Colors.BOLD)
        print("💡 You can now inspect the file duration and use it in the final composition")
        print("🎬 Next: Run ./create_final_noir_composition.py")
        
        return True
        
    except ClientError as e:
        print_styled(f"❌ AWS Polly error: {e}", Colors.RED)
        return False
    except Exception as e:
        print_styled(f"❌ Error generating title narration: {e}", Colors.RED)
        return False

def main():
    if generate_ruth_title_narration():
        print("\\n📝 To check the duration of Ruth's narration, run:")
        print("ffprobe -v quiet -show_entries format=duration -of csv=p=0 ruth_title_narration.mp3")
    else:
        print_styled("❌ Failed to generate Ruth's title narration", Colors.RED)
        sys.exit(1)

if __name__ == "__main__":
    main()
