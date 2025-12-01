"""Audio Generator for PawLegal courtroom narration using Amazon Polly.

Generates dramatic audio narration of court proceedings with role-specific voices.
"""

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from dataclasses import dataclass, field
from typing import Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class AudioResult:
    """Result of audio generation."""
    audio_data: bytes
    format: str  # "mp3", "ogg_vorbis", "pcm"
    voice_id: str
    success: bool
    error: Optional[str] = None


@dataclass
class FullAudioResult:
    """Complete audio for all proceedings."""
    prosecution_audio: Optional[AudioResult] = None
    defense_audio: Optional[AudioResult] = None
    verdict_audio: Optional[AudioResult] = None
    success: bool = True
    error: Optional[str] = None


class AudioGenerator:
    """Generates courtroom audio using Amazon Polly.
    
    Uses distinct neural voices for different courtroom roles to create
    an immersive courtroom experience.
    """
    
    # Voice role mapping - distinct neural voices for each courtroom role
    VOICE_ROLES = {
        "judge": "Matthew",        # Authoritative neural voice
        "prosecutor": "Stephen",   # Assertive neural voice  
        "defense": "Joanna",       # Passionate neural voice
        "narrator": "Ruth",        # Neutral narrator voice
    }
    
    # Supported output formats
    SUPPORTED_FORMATS = {"mp3", "ogg_vorbis", "pcm"}
    
    def __init__(self, region_name: str = "us-east-1"):
        """Initialize the AudioGenerator with Polly client.
        
        Args:
            region_name: AWS region for Polly service.
        """
        self.region_name = region_name
        self.polly_client = boto3.client('polly', region_name=region_name)

    def generate_audio(
        self,
        text: str,
        role: str,
        output_format: str = "mp3"
    ) -> AudioResult:
        """Generate audio for a courtroom role.
        
        Args:
            text: The text to convert to speech.
            role: The courtroom role (judge, prosecutor, defense, narrator).
            output_format: Audio format (mp3, ogg_vorbis, pcm).
        
        Returns:
            AudioResult with audio bytes and metadata.
        """
        # Validate output format
        if output_format not in self.SUPPORTED_FORMATS:
            return AudioResult(
                audio_data=b"",
                format=output_format,
                voice_id="",
                success=False,
                error=f"Unsupported format: {output_format}. Supported: {self.SUPPORTED_FORMATS}"
            )
        
        # Get voice for role, default to narrator
        voice_id = self.VOICE_ROLES.get(role, self.VOICE_ROLES["narrator"])
        
        # Sanitize text - remove unsupported characters
        sanitized_text = self._sanitize_text(text)
        
        if not sanitized_text.strip():
            return AudioResult(
                audio_data=b"",
                format=output_format,
                voice_id=voice_id,
                success=False,
                error="Empty text after sanitization"
            )
        
        try:
            response = self.polly_client.synthesize_speech(
                Text=sanitized_text,
                OutputFormat=output_format,
                VoiceId=voice_id,
                Engine="neural"
            )
            
            # Read audio stream
            audio_data = response['AudioStream'].read()
            
            return AudioResult(
                audio_data=audio_data,
                format=output_format,
                voice_id=voice_id,
                success=True,
                error=None
            )
            
        except (BotoCoreError, ClientError) as e:
            logger.error(f"Polly error generating audio: {e}")
            return AudioResult(
                audio_data=b"",
                format=output_format,
                voice_id=voice_id,
                success=False,
                error=str(e)
            )
    
    def _sanitize_text(self, text: str) -> str:
        """Sanitize text for Polly synthesis.
        
        Removes or replaces characters that may cause issues with Polly.
        
        Args:
            text: Raw text input.
        
        Returns:
            Sanitized text safe for Polly.
        """
        if not text:
            return ""
        
        # Replace common problematic characters
        sanitized = text.replace('\x00', '')  # Null bytes
        sanitized = sanitized.replace('\r\n', '\n')  # Normalize line endings
        sanitized = sanitized.replace('\r', '\n')
        
        # Polly has a 3000 character limit per request for neural voices
        # Truncate if necessary
        if len(sanitized) > 3000:
            sanitized = sanitized[:2997] + "..."
        
        return sanitized
    
    def generate_full_proceedings_audio(
        self,
        prosecution_closing: str,
        defense_closing: str,
        verdict_declaration: str
    ) -> FullAudioResult:
        """Generate complete audio for all proceedings.
        
        Generates audio for prosecution closing, defense closing, and verdict
        declaration using appropriate voices for each role.
        
        Args:
            prosecution_closing: The prosecution's closing statement.
            defense_closing: The defense's closing statement.
            verdict_declaration: The judge's verdict declaration.
        
        Returns:
            FullAudioResult with all audio segments.
        """
        errors = []
        
        # Generate prosecution audio
        prosecution_audio = self.generate_audio(
            text=prosecution_closing,
            role="prosecutor",
            output_format="mp3"
        )
        if not prosecution_audio.success:
            errors.append(f"Prosecution audio: {prosecution_audio.error}")
        
        # Generate defense audio
        defense_audio = self.generate_audio(
            text=defense_closing,
            role="defense",
            output_format="mp3"
        )
        if not defense_audio.success:
            errors.append(f"Defense audio: {defense_audio.error}")
        
        # Generate verdict audio
        verdict_audio = self.generate_audio(
            text=verdict_declaration,
            role="judge",
            output_format="mp3"
        )
        if not verdict_audio.success:
            errors.append(f"Verdict audio: {verdict_audio.error}")
        
        # Determine overall success
        success = prosecution_audio.success and defense_audio.success and verdict_audio.success
        error_msg = "; ".join(errors) if errors else None
        
        return FullAudioResult(
            prosecution_audio=prosecution_audio,
            defense_audio=defense_audio,
            verdict_audio=verdict_audio,
            success=success,
            error=error_msg
        )
