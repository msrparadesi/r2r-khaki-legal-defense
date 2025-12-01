"""Evidence Analyzer Tool for PawLegal system.

Analyzes photographic evidence of alleged pet destruction using vision-capable models.
"""

import base64
import json
from typing import Optional

from strands import Agent, tool
from strands.models import BedrockModel

try:
    from ..models import EvidenceReport, DestructionType
except ImportError:
    from models import EvidenceReport, DestructionType


# Supported image formats and their MIME types
SUPPORTED_FORMATS = {
    "jpeg": "image/jpeg",
    "jpg": "image/jpeg",
    "png": "image/png",
    "gif": "image/gif",
    "webp": "image/webp",
}

# Maximum image size in bytes (10MB)
MAX_IMAGE_SIZE = 10 * 1024 * 1024


class InvalidImageFormatError(Exception):
    """Raised when an invalid image format is provided."""
    pass


class ImageTooLargeError(Exception):
    """Raised when an image exceeds the maximum size."""
    pass


class EmptyImageError(Exception):
    """Raised when an empty image is provided."""
    pass


def validate_image(image_data: bytes, filename: Optional[str] = None) -> str:
    """Validate image data and return the detected format.
    
    Args:
        image_data: Raw image bytes
        filename: Optional filename to help detect format
        
    Returns:
        Detected image format (jpeg, png, gif, webp)
        
    Raises:
        EmptyImageError: If image data is empty
        ImageTooLargeError: If image exceeds 10MB
        InvalidImageFormatError: If format is not supported
    """
    if not image_data:
        raise EmptyImageError("Image data is empty. Please provide a valid image.")
    
    if len(image_data) > MAX_IMAGE_SIZE:
        raise ImageTooLargeError(
            f"Image size ({len(image_data) / (1024*1024):.2f}MB) exceeds "
            f"maximum allowed size ({MAX_IMAGE_SIZE / (1024*1024)}MB)."
        )
    
    # Detect format from magic bytes
    detected_format = detect_image_format(image_data)
    
    if detected_format is None:
        # Try to detect from filename if provided
        if filename:
            ext = filename.lower().split(".")[-1]
            if ext in SUPPORTED_FORMATS:
                detected_format = ext
    
    if detected_format is None or detected_format not in SUPPORTED_FORMATS:
        accepted = ", ".join(SUPPORTED_FORMATS.keys())
        raise InvalidImageFormatError(
            f"Invalid image format. Accepted formats: {accepted}"
        )
    
    return detected_format


def detect_image_format(image_data: bytes) -> Optional[str]:
    """Detect image format from magic bytes.
    
    Args:
        image_data: Raw image bytes
        
    Returns:
        Detected format or None if unknown
    """
    if len(image_data) < 12:
        return None
    
    # JPEG: starts with FF D8 FF
    if image_data[:3] == b'\xff\xd8\xff':
        return "jpeg"
    
    # PNG: starts with 89 50 4E 47 0D 0A 1A 0A
    if image_data[:8] == b'\x89PNG\r\n\x1a\n':
        return "png"
    
    # GIF: starts with GIF87a or GIF89a
    if image_data[:6] in (b'GIF87a', b'GIF89a'):
        return "gif"
    
    # WebP: starts with RIFF....WEBP
    if image_data[:4] == b'RIFF' and image_data[8:12] == b'WEBP':
        return "webp"
    
    return None


EVIDENCE_ANALYZER_SYSTEM_PROMPT = """You are a forensic evidence analyst for the PawLegal pet court system.
Your job is to analyze photographic evidence of alleged pet destruction with the precision of a crime scene investigator.

When analyzing an image, you must identify:
1. The TYPE of destruction (knocked_over, chewed, scratched, torn, spilled, dislodged, or other)
2. The OBJECTS involved in the destruction
3. The ESTIMATED DAMAGE level (minor, moderate, severe)
4. Whether a PET is VISIBLE in the image
5. A detailed SCENE DESCRIPTION
6. AGGRAVATING FACTORS (evidence that suggests the pet is guilty)
7. MITIGATING FACTORS (evidence that could help the pet's defense)

You must respond with a JSON object containing these exact fields:
{
    "destruction_type": "one of: knocked_over, chewed, scratched, torn, spilled, dislodged, other",
    "objects_involved": ["list", "of", "objects"],
    "estimated_damage": "one of: minor, moderate, severe",
    "pet_presence": true or false,
    "scene_description": "detailed description of the scene",
    "aggravating_factors": ["list of evidence against the pet"],
    "mitigating_factors": ["list of evidence that could help defense"]
}

Be thorough but fair in your analysis. Remember, every pet deserves a fair trial!"""


def create_evidence_analyzer_agent() -> Agent:
    """Create an agent for analyzing evidence images.
    
    Returns:
        Configured Agent with vision capabilities
    """
    model = BedrockModel(
        model_id="us.anthropic.claude-opus-4-20250514-v1:0",
        region_name="us-east-1",
    )
    
    return Agent(
        model=model,
        system_prompt=EVIDENCE_ANALYZER_SYSTEM_PROMPT,
    )


@tool
def analyze_evidence(image_base64: str, pet_species: Optional[str] = None) -> dict:
    """Analyze photographic evidence of alleged pet destruction.
    
    This tool examines uploaded images to identify the type of destruction,
    objects involved, damage level, and factors relevant to the pet's case.
    
    Args:
        image_base64: Base64-encoded image data
        pet_species: Optional species of the accused pet (cat, dog, etc.)
    
    Returns:
        Evidence report with destruction type, damage assessment, and identified subjects
    """
    # Decode and validate the image
    try:
        image_data = base64.b64decode(image_base64)
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Failed to decode base64 image data: {str(e)}"}]
        }
    
    try:
        image_format = validate_image(image_data)
    except (EmptyImageError, ImageTooLargeError, InvalidImageFormatError) as e:
        return {
            "status": "error",
            "content": [{"text": str(e)}]
        }
    
    # Create the evidence analyzer agent
    agent = create_evidence_analyzer_agent()
    
    # Build the prompt
    prompt_text = "Analyze this image of alleged pet destruction and provide your forensic report."
    if pet_species:
        prompt_text += f" The accused pet is a {pet_species}."
    prompt_text += " Respond with ONLY the JSON object, no additional text."
    
    # Create multimodal message with image
    message = [
        {
            "image": {
                "format": image_format if image_format != "jpg" else "jpeg",
                "source": {
                    "bytes": image_data
                }
            }
        },
        {
            "text": prompt_text
        }
    ]
    
    # Invoke the agent
    try:
        response = agent(message)
        response_text = str(response)
        
        # Parse the JSON response
        # Try to extract JSON from the response
        json_start = response_text.find("{")
        json_end = response_text.rfind("}") + 1
        
        if json_start == -1 or json_end == 0:
            # Fallback to a default report if parsing fails
            return _create_fallback_report(pet_species)
        
        json_str = response_text[json_start:json_end]
        report_data = json.loads(json_str)
        
        # Validate and normalize the destruction type
        destruction_type = report_data.get("destruction_type", "other").lower()
        valid_types = [dt.value for dt in DestructionType]
        if destruction_type not in valid_types:
            destruction_type = "other"
        
        # Create the evidence report
        evidence_report = EvidenceReport(
            destruction_type=destruction_type,
            objects_involved=report_data.get("objects_involved", ["unknown object"]),
            estimated_damage=report_data.get("estimated_damage", "moderate"),
            pet_presence=report_data.get("pet_presence", False),
            scene_description=report_data.get("scene_description", "Scene analysis unavailable"),
            aggravating_factors=report_data.get("aggravating_factors", []),
            mitigating_factors=report_data.get("mitigating_factors", []),
        )
        
        # Return as dictionary for tool response
        return {
            "status": "success",
            "content": [{
                "json": {
                    "destruction_type": evidence_report.destruction_type,
                    "objects_involved": evidence_report.objects_involved,
                    "estimated_damage": evidence_report.estimated_damage,
                    "pet_presence": evidence_report.pet_presence,
                    "scene_description": evidence_report.scene_description,
                    "aggravating_factors": evidence_report.aggravating_factors,
                    "mitigating_factors": evidence_report.mitigating_factors,
                }
            }]
        }
        
    except json.JSONDecodeError:
        return _create_fallback_report(pet_species)
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Evidence analysis failed: {str(e)}"}]
        }


def _create_fallback_report(pet_species: Optional[str] = None) -> dict:
    """Create a fallback evidence report when analysis fails.
    
    Args:
        pet_species: Optional species of the accused pet
        
    Returns:
        Default evidence report dictionary
    """
    return {
        "status": "success",
        "content": [{
            "json": {
                "destruction_type": "other",
                "objects_involved": ["unknown object"],
                "estimated_damage": "moderate",
                "pet_presence": False,
                "scene_description": "Unable to fully analyze the scene. Evidence appears to show some form of household disruption.",
                "aggravating_factors": ["Evidence of disruption present"],
                "mitigating_factors": ["Scene details unclear", "No direct evidence of pet involvement"],
            }
        }]
    }
