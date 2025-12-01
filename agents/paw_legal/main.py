"""PawLegal AgentCore Entrypoint.

This module provides the BedrockAgentCoreApp entrypoint for deploying
the PawLegal agent to AgentCore Runtime.
"""

import base64
from typing import Any

from bedrock_agentcore.runtime import BedrockAgentCoreApp

try:
    from .agent import PawLegalOrchestrator
except ImportError:
    from agent import PawLegalOrchestrator

app = BedrockAgentCoreApp()


@app.entrypoint
def invoke(payload: dict[str, Any], context: Any) -> dict[str, Any]:
    """Process a pet legal case through the PawLegal system.
    
    Args:
        payload: Request payload containing:
            - image_base64 (str): Base64-encoded image of the destruction evidence
            - pet_name (str, optional): Name of the accused pet
            - pet_species (str, optional): Species of the pet (cat, dog, etc.)
            - s3_bucket (str, optional): S3 bucket name for uploading artifacts
            - enable_audio (bool, optional): Whether to generate audio narration (default: True)
        context: AgentCore runtime context
    
    Returns:
        Dictionary containing:
            - case_number: Unique case identifier
            - verdict: The judge's ruling (innocent, justified, guilty_mitigated)
            - transcript: Complete case transcript
            - certificate_pdf (optional): Base64-encoded PDF certificate if eligible
            - certificate_url (optional): S3 presigned URL for certificate download
            - transcript_pdf_url (optional): S3 presigned URL for formal PDF transcript
            - audio_urls (optional): Dictionary with presigned URLs for audio files:
                - prosecution_audio_url: URL for prosecution closing statement audio
                - defense_audio_url: URL for defense closing statement audio
                - verdict_audio_url: URL for verdict declaration audio
            - success: Boolean indicating successful processing
            - error (optional): Error message if processing failed
    """
    try:
        # Extract payload parameters
        image_base64 = payload.get("image_base64")
        pet_name = payload.get("pet_name")
        pet_species = payload.get("pet_species")
        s3_bucket = payload.get("s3_bucket")
        enable_audio = payload.get("enable_audio", True)
        
        # Validate required input
        if not image_base64:
            return {
                "success": False,
                "error": "Missing required field: image_base64. Please provide base64-encoded image data."
            }
        
        # Decode image data
        try:
            image_data = base64.b64decode(image_base64)
        except Exception as e:
            return {
                "success": False,
                "error": f"Invalid base64 image data: {str(e)}"
            }
        
        # Process the case
        orchestrator = PawLegalOrchestrator(
            enable_audio=enable_audio,
            s3_bucket=s3_bucket
        )
        case_result = orchestrator.process_case(
            image_data=image_data,
            pet_name=pet_name,
            pet_species=pet_species
        )
        
        # Build response
        response = {
            "success": True,
            "case_number": case_result.case_number,
            "verdict": case_result.verdict.ruling,
            "verdict_declaration": case_result.verdict.courtroom_declaration,
            "transcript": case_result.transcript,
            "pet_name": case_result.pet_name,
            "pet_species": case_result.pet_species,
            "timestamp": case_result.timestamp.isoformat(),
        }
        
        # Include certificate if generated
        if case_result.certificate_pdf:
            response["certificate_pdf"] = base64.b64encode(
                case_result.certificate_pdf
            ).decode("utf-8")
            response["certificate_eligible"] = True
        else:
            response["certificate_eligible"] = False
        
        # Include S3 URLs if available (Requirements 1.1, 2.1, 5.4)
        if case_result.s3_urls:
            # Certificate URL (Requirement 5.4)
            if case_result.s3_urls.certificate_url:
                response["certificate_url"] = case_result.s3_urls.certificate_url
            
            # Transcript PDF URL (Requirement 2.1)
            if case_result.s3_urls.transcript_url:
                response["transcript_pdf_url"] = case_result.s3_urls.transcript_url
            
            # Audio URLs (Requirement 1.1)
            audio_urls = {}
            if case_result.s3_urls.prosecution_audio_url:
                audio_urls["prosecution_audio_url"] = case_result.s3_urls.prosecution_audio_url
            if case_result.s3_urls.defense_audio_url:
                audio_urls["defense_audio_url"] = case_result.s3_urls.defense_audio_url
            if case_result.s3_urls.verdict_audio_url:
                audio_urls["verdict_audio_url"] = case_result.s3_urls.verdict_audio_url
            
            if audio_urls:
                response["audio_urls"] = audio_urls
        
        # Include audio generation status
        if case_result.audio_files and case_result.audio_files.has_audio():
            response["audio_generated"] = True
        else:
            response["audio_generated"] = False
        
        return response
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Case processing failed: {str(e)}"
        }


if __name__ == "__main__":
    app.run()
