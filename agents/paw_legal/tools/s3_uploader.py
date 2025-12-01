"""S3 Certificate Uploader for PawLegal system.

Uploads certificates to S3 and generates presigned URLs for sharing.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import boto3
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)


@dataclass
class S3UploadResult:
    """Result of S3 certificate upload."""
    success: bool
    object_key: Optional[str] = None
    presigned_url: Optional[str] = None
    expiration_seconds: Optional[int] = None
    error: Optional[str] = None


class S3CertificateUploader:
    """Uploads certificates to S3 and generates presigned URLs.
    
    This class handles uploading certificate PDFs to an S3 bucket and
    generating presigned URLs for secure, time-limited access.
    """
    
    DEFAULT_EXPIRATION = 86400  # 24 hours in seconds
    
    def __init__(
        self,
        bucket_name: str,
        region_name: str = "us-east-1",
        url_expiration_seconds: int = DEFAULT_EXPIRATION
    ):
        """Initialize the S3 certificate uploader.
        
        Args:
            bucket_name: S3 bucket name for certificate uploads.
            region_name: AWS region for S3 client.
            url_expiration_seconds: Presigned URL expiration in seconds (default: 24 hours).
        """
        self.bucket_name = bucket_name
        self.region_name = region_name
        self.url_expiration = url_expiration_seconds
        self.s3_client = boto3.client('s3', region_name=region_name)

    def _get_case_prefix(self, case_number: str) -> str:
        """Get the S3 prefix for a case.
        
        Format: cases/{case_number}/
        
        Args:
            case_number: Unique case identifier.
        
        Returns:
            S3 prefix string for the case.
        """
        return f"cases/{case_number}"

    def _generate_object_key(
        self,
        case_number: str,
        pet_name: Optional[str] = None
    ) -> str:
        """Generate S3 object key for certificate.
        
        Format: cases/{case_number}/certificate_{pet_name}.pdf
        
        Args:
            case_number: Unique case identifier.
            pet_name: Optional pet name for the key.
        
        Returns:
            S3 object key string.
        """
        prefix = self._get_case_prefix(case_number)
        safe_pet_name = self._sanitize_filename(pet_name) if pet_name else "pet"
        return f"{prefix}/certificate_{safe_pet_name}.pdf"
    
    def _sanitize_filename(self, name: str) -> str:
        """Sanitize a string for use in S3 object keys.
        
        Args:
            name: Original name string.
        
        Returns:
            Sanitized name safe for S3 keys.
        """
        if not name:
            return "unknown"
        # Replace spaces and special chars with underscores
        sanitized = "".join(c if c.isalnum() else "_" for c in name)
        return sanitized.lower().strip("_") or "unknown"

    def upload_certificate(
        self,
        certificate_pdf: bytes,
        case_number: str,
        pet_name: Optional[str] = None
    ) -> S3UploadResult:
        """Upload certificate to S3 and return presigned URL.
        
        Args:
            certificate_pdf: PDF file content as bytes.
            case_number: Unique case identifier (used in object key).
            pet_name: Optional pet name for the object key.
        
        Returns:
            S3UploadResult with presigned URL and metadata on success,
            or error information on failure.
        """
        object_key = self._generate_object_key(case_number, pet_name)
        
        try:
            # Upload PDF to S3 with content-type metadata
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=certificate_pdf,
                ContentType="application/pdf"
            )
            
            # Generate presigned URL for download
            presigned_url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': object_key
                },
                ExpiresIn=self.url_expiration
            )
            
            logger.info(f"Certificate uploaded successfully: {object_key}")
            
            return S3UploadResult(
                success=True,
                object_key=object_key,
                presigned_url=presigned_url,
                expiration_seconds=self.url_expiration
            )
            
        except (BotoCoreError, ClientError) as e:
            error_msg = f"S3 upload failed: {str(e)}"
            logger.error(f"Certificate upload error for {object_key}: {e}")
            return S3UploadResult(
                success=False,
                object_key=object_key,
                error=error_msg
            )

    def upload_audio(
        self,
        audio_data: bytes,
        case_number: str,
        audio_type: str
    ) -> S3UploadResult:
        """Upload audio file to S3 and return presigned URL.
        
        Args:
            audio_data: MP3 audio content as bytes.
            case_number: Unique case identifier.
            audio_type: Type of audio (prosecution, defense, verdict).
        
        Returns:
            S3UploadResult with presigned URL on success.
        """
        prefix = self._get_case_prefix(case_number)
        object_key = f"{prefix}/audio_{audio_type}.mp3"
        
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=audio_data,
                ContentType="audio/mpeg"
            )
            
            presigned_url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': object_key},
                ExpiresIn=self.url_expiration
            )
            
            logger.info(f"Audio uploaded successfully: {object_key}")
            return S3UploadResult(
                success=True,
                object_key=object_key,
                presigned_url=presigned_url,
                expiration_seconds=self.url_expiration
            )
        except (BotoCoreError, ClientError) as e:
            logger.error(f"Audio upload error for {object_key}: {e}")
            return S3UploadResult(success=False, object_key=object_key, error=str(e))

    def generate_presigned_url(
        self,
        object_key: str,
        expiration: Optional[int] = None
    ) -> str:
        """Generate a presigned URL for an existing object.
        
        Args:
            object_key: S3 object key.
            expiration: Optional custom expiration in seconds.
        
        Returns:
            Presigned URL string.
        
        Raises:
            ClientError: If URL generation fails.
        """
        return self.s3_client.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': self.bucket_name,
                'Key': object_key
            },
            ExpiresIn=expiration or self.url_expiration
        )
