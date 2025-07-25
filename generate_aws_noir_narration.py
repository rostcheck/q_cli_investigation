#!/usr/bin/env python3
"""
AWS Polly Noir Detective Narration Generator
Uses Amazon Polly Neural TTS with asynchronous synthesis for long texts
"""
import os
import sys
import time
import subprocess
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import re
import uuid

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

def get_aws_clients():
    """Initialize AWS Polly and S3 clients."""
    try:
        # Create clients
        polly_client = boto3.client('polly', region_name='us-east-1')
        s3_client = boto3.client('s3', region_name='us-east-1')
        
        # Test the connection
        polly_client.describe_voices(Engine='neural', LanguageCode='en-US')
        
        print_styled("✅ AWS clients initialized successfully", Colors.GREEN)
        return polly_client, s3_client
    except NoCredentialsError:
        print_styled("❌ AWS credentials not found. Please configure AWS CLI or set environment variables.", Colors.RED)
        return None, None
    except ClientError as e:
        print_styled(f"❌ AWS client error: {e}", Colors.RED)
        return None, None
    except Exception as e:
        print_styled(f"❌ Error initializing AWS clients: {e}", Colors.RED)
        return None, None

def get_noir_voices(polly_client):
    """Get available neural voices suitable for noir narration."""
    print_styled("\n🎭 Finding the perfect noir detective voice...", Colors.BLUE)
    
    try:
        # Get neural voices for English
        response = polly_client.describe_voices(
            Engine='neural',
            LanguageCode='en-US'
        )
        
        voices = response.get('Voices', [])
        
        # Score voices based on suitability for noir narration
        noir_suitable_voices = []
        preferred_voices = {
            'Matthew': {'score': 10, 'reason': 'Smooth, natural tone perfect for storytelling'},
            'Justin': {'score': 9, 'reason': 'Clear and expressive, excellent for narration'},
            'Joey': {'score': 6, 'reason': 'Casual yet expressive, but can be slow'},
            'Stephen': {'score': 8, 'reason': 'Deep, authoritative voice'},
        }
        
        for voice in voices:
            voice_id = voice['Id']
            gender = voice['Gender']
            
            # Prefer male voices for noir detective narration
            base_score = 5 if gender == 'Male' else 2
            
            # Add bonus for preferred voices
            if voice_id in preferred_voices:
                base_score += preferred_voices[voice_id]['score']
                reason = preferred_voices[voice_id]['reason']
            else:
                reason = f"{gender} voice, suitable for narration"
            
            noir_suitable_voices.append({
                'voice': voice,
                'score': base_score,
                'reason': reason
            })
        
        # Sort by score (highest first)
        noir_suitable_voices.sort(key=lambda x: x['score'], reverse=True)
        
        # Display top 3 recommended voices
        print_styled("\n🎤 Top recommended voices for noir narration:", Colors.BLUE)
        for i, voice_info in enumerate(noir_suitable_voices[:3]):
            voice = voice_info['voice']
            reason = voice_info['reason']
            print(f"{i+1}. {voice['Id']} ({voice['Gender']}) - {reason}")
        
        return noir_suitable_voices
        
    except Exception as e:
        print_styled(f"❌ Error getting voices: {e}", Colors.RED)
        return []

def select_voice(noir_voices):
    """Allow user to select a voice or use the top recommendation."""
    if not noir_voices:
        return None
        
    print("\nWould you like to select a specific voice? (y/n)")
    print("(If no, the top recommended voice will be used automatically)")
    
    if input("> ").lower().startswith("y"):
        print("\nEnter the number of the voice you want to use:")
        choice = input("> ").strip()
        
        try:
            index = int(choice) - 1
            if 0 <= index < len(noir_voices):
                selected_voice = noir_voices[index]['voice']
                print_styled(f"Selected: {selected_voice['Id']}", Colors.GREEN)
                return selected_voice['Id']
            else:
                print_styled("❌ Invalid selection. Using top recommended voice.", Colors.YELLOW)
        except ValueError:
            print_styled("❌ Invalid input. Using top recommended voice.", Colors.YELLOW)
    
    # Use the top recommended voice
    best_voice = noir_voices[0]['voice']
    print_styled(f"\n✅ Using recommended voice: {best_voice['Id']}", Colors.GREEN)
    return best_voice['Id']

def enhance_text_with_ssml(text):
    """Enhance the text with SSML tags for better noir narration (neural engine compatible)."""
    # Clean the text first - remove any markdown formatting that might be read aloud
    clean_text = re.sub(r'^#.*$', '', text, flags=re.MULTILINE)  # Remove markdown headers
    clean_text = re.sub(r'\[.*?\]', '', clean_text)  # Remove markdown links/references
    clean_text = re.sub(r'\*\*(.*?)\*\*', r'\1', clean_text)  # Remove bold markdown
    clean_text = re.sub(r'\*(.*?)\*', r'\1', clean_text)  # Remove italic markdown
    clean_text = re.sub(r'`(.*?)`', r'\1', clean_text)  # Remove code markdown
    clean_text = re.sub(r'\n\s*\n', '\n\n', clean_text)  # Clean up extra whitespace
    
    # Fix pronunciation issues
    clean_text = re.sub(r'\bvscode\b', 'VS Code', clean_text, flags=re.IGNORECASE)
    clean_text = re.sub(r'\bSQLite\b', 'sequel lite', clean_text, flags=re.IGNORECASE)
    clean_text = re.sub(r'\bjavascript/typescript\b', 'javascript or typescript', clean_text, flags=re.IGNORECASE)
    clean_text = re.sub(r'--resume\b', 'resume', clean_text)  # Remove double dash for resume flag
    
    # Fix directory paths to be more conversational (avoiding "directory directory")
    clean_text = re.sub(r'~/.aws/amazonq/history/', 'the AWS Amazon Q history folder', clean_text)
    clean_text = re.sub(r'~/Library/Application Support/amazon-q/', 'the Amazon Q application support folder', clean_text)
    clean_text = re.sub(r'\.sqlite3', ' sequel lite database', clean_text)
    clean_text = re.sub(r'data\.sqlite3', 'data sequel lite database', clean_text)
    
    # Make other technical paths more conversational
    clean_text = re.sub(r'/([a-zA-Z0-9_-]+/)+([a-zA-Z0-9_.-]+)', r'the \2 file', clean_text)  # Generic path simplification
    
    clean_text = clean_text.strip()
    
    # Use very basic SSML - just speak tags without pauses
    ssml_text = f"""<speak>
{clean_text}
</speak>"""
    
    return ssml_text

def count_billed_characters(ssml_text):
    """Count billed characters (excluding SSML tags)."""
    # Remove SSML tags to count only billed characters
    clean_text = re.sub(r'<[^>]+>', '', ssml_text)
    return len(clean_text)

def create_s3_bucket_if_needed(s3_client, bucket_name):
    """Create S3 bucket if it doesn't exist."""
    try:
        s3_client.head_bucket(Bucket=bucket_name)
        print_styled(f"✅ Using existing S3 bucket: {bucket_name}", Colors.GREEN)
        return True
    except ClientError as e:
        error_code = int(e.response['Error']['Code'])
        if error_code == 404:
            # Bucket doesn't exist, create it
            try:
                s3_client.create_bucket(Bucket=bucket_name)
                print_styled(f"✅ Created S3 bucket: {bucket_name}", Colors.GREEN)
                return True
            except ClientError as create_error:
                print_styled(f"❌ Error creating S3 bucket: {create_error}", Colors.RED)
                return False
        else:
            print_styled(f"❌ Error checking S3 bucket: {e}", Colors.RED)
            return False

def generate_narration(polly_client, s3_client, text_file_path):
    """Generate narration using Amazon Polly asynchronous synthesis."""
    # Read the narration text
    try:
        with open(text_file_path, "r") as f:
            narration_text = f.read()
    except Exception as e:
        print_styled(f"❌ Error reading narration text file: {e}", Colors.RED)
        return None
    
    # Get and select the best voice for noir narration
    noir_voices = get_noir_voices(polly_client)
    if not noir_voices:
        print_styled("❌ Could not find suitable voices. Exiting.", Colors.RED)
        return None
        
    voice_id = select_voice(noir_voices)
    if not voice_id:
        print_styled("❌ Could not select a voice. Exiting.", Colors.RED)
        return None
    
    # Enhance text with SSML for better noir narration
    print_styled("\\n🎭 Enhancing text with SSML for noir atmosphere...", Colors.BLUE)
    enhanced_text = enhance_text_with_ssml(narration_text)
    
    # Check character limits
    total_chars = len(enhanced_text)
    billed_chars = count_billed_characters(enhanced_text)
    
    print(f"Total characters (including SSML): {total_chars:,}")
    print(f"Billed characters (text only): {billed_chars:,}")
    
    if total_chars > 200000:
        print_styled("❌ Text is too long even for asynchronous synthesis (200,000 character limit)", Colors.RED)
        return None
    elif billed_chars > 100000:
        print_styled("❌ Text has too many billed characters for asynchronous synthesis (100,000 limit)", Colors.RED)
        return None
    
    # Create S3 bucket for output
    bucket_name = f"polly-noir-narration-{uuid.uuid4().hex[:8]}"
    if not create_s3_bucket_if_needed(s3_client, bucket_name):
        return None
    
    # Define output paths with voice name in filename
    output_dir = os.path.dirname(os.path.abspath(text_file_path))
    local_output_file = os.path.join(output_dir, f"aws_noir_detective_narration_{voice_id.lower()}.mp3")
    s3_output_key = f"noir_detective_narration_{voice_id.lower()}.mp3"
    
    print_styled("\\n🎙️ Starting asynchronous narration generation with AWS Polly...", Colors.BLUE)
    
    try:
        start_time = time.time()
        
        # Start asynchronous speech synthesis task
        response = polly_client.start_speech_synthesis_task(
            Text=enhanced_text,
            TextType='ssml',
            VoiceId=voice_id,
            OutputFormat='mp3',
            Engine='generative',
            OutputS3BucketName=bucket_name,
            OutputS3KeyPrefix=s3_output_key.replace('.mp3', '')
        )
        
        task_id = response['SynthesisTask']['TaskId']
        print(f"📋 Synthesis task started with ID: {task_id}")
        
        # Poll for task completion
        print("⏳ Waiting for synthesis to complete...")
        while True:
            task_status = polly_client.get_speech_synthesis_task(TaskId=task_id)
            status = task_status['SynthesisTask']['TaskStatus']
            
            if status == 'completed':
                print_styled("✅ Synthesis completed!", Colors.GREEN)
                break
            elif status == 'failed':
                failure_reason = task_status['SynthesisTask'].get('TaskStatusReason', 'Unknown error')
                print_styled(f"❌ Synthesis failed: {failure_reason}", Colors.RED)
                return None
            else:
                print(f"Status: {status}... (waiting 5 seconds)")
                time.sleep(5)
        
        # Download the generated audio from S3
        print_styled("📥 Downloading generated audio from S3...", Colors.BLUE)
        s3_output_uri = task_status['SynthesisTask']['OutputUri']
        
        # Extract the actual S3 key from the output URI
        # The URI format is: https://s3.region.amazonaws.com/bucket/key
        s3_key = s3_output_uri.split('/')[-1]
        
        s3_client.download_file(bucket_name, s3_key, local_output_file)
        
        # Clean up S3 bucket and object
        try:
            s3_client.delete_object(Bucket=bucket_name, Key=s3_key)
            s3_client.delete_bucket(Bucket=bucket_name)
            print_styled("🧹 Cleaned up temporary S3 resources", Colors.GREEN)
        except Exception as cleanup_error:
            print_styled(f"⚠️ Warning: Could not clean up S3 resources: {cleanup_error}", Colors.YELLOW)
        
        elapsed_time = time.time() - start_time
        print_styled(f"✅ Narration generated in {elapsed_time:.1f} seconds!", Colors.GREEN)
        print(f"📂 Saved to: {local_output_file}")
        
        # Estimate cost
        estimated_cost = (billed_chars / 1_000_000) * 16  # $16 per million characters for neural voices
        print(f"💰 Estimated cost: ${estimated_cost:.4f} (based on {billed_chars:,} billed characters)")
        
        return local_output_file
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print_styled(f"❌ AWS Polly error ({error_code}): {error_message}", Colors.RED)
        return None
    except Exception as e:
        print_styled(f"❌ Error generating narration: {e}", Colors.RED)
        return None

def main():
    print_styled("\\n🕵️ AWS POLLY NOIR DETECTIVE NARRATION GENERATOR 🎙️", Colors.HEADER + Colors.BOLD)
    print("Turn your mystery text into a dramatic noir audio narration using Amazon Polly")
    print("Using asynchronous synthesis for handling long texts (up to 100,000 billed characters)")
    
    # Initialize AWS clients
    polly_client, s3_client = get_aws_clients()
    if not polly_client or not s3_client:
        print_styled("❌ Could not initialize AWS clients. Please check your AWS configuration.", Colors.RED)
        return
    
    # Define the path to the narration text file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    narration_file = os.path.join(script_dir, "noir_narration.txt")
    
    if not os.path.exists(narration_file):
        print_styled(f"❌ Narration file not found: {narration_file}", Colors.RED)
        return
    
    # Generate the narration
    output_file = generate_narration(polly_client, s3_client, narration_file)
    
    if output_file:
        print_styled("\\n🎉 Narration process completed successfully!", Colors.GREEN + Colors.BOLD)
        print("💳 This used AWS Polly's pay-per-use pricing - you only pay for what you generate!")
        print(f"📂 Audio file saved to: {output_file}")
        print("💡 You can play it using QuickLook (spacebar) or any audio player")

if __name__ == "__main__":
    main()
