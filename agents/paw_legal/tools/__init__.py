"""PawLegal tool implementations."""

try:
    from .evidence_analyzer import (
        analyze_evidence,
        validate_image,
        detect_image_format,
        InvalidImageFormatError,
        ImageTooLargeError,
        EmptyImageError,
        SUPPORTED_FORMATS,
        MAX_IMAGE_SIZE,
    )
    from .prosecutor import (
        prosecutor_agent,
        create_prosecutor_agent,
    )
    from .defense import (
        defense_attorney_agent,
        create_defense_agent,
    )
    from .judge import (
        judge_agent,
        create_judge_agent,
    )
    from .certificate import (
        generate_certificate,
        generate_case_number,
        create_certificate_pdf,
    )
    from .audio_generator import (
        AudioGenerator,
        AudioResult,
        FullAudioResult,
    )
    from .s3_uploader import (
        S3CertificateUploader,
        S3UploadResult,
    )
    from .memory_manager import (
        MemoryManager,
        CaseMemoryRecord,
    )
except ImportError:
    from evidence_analyzer import (
        analyze_evidence,
        validate_image,
        detect_image_format,
        InvalidImageFormatError,
        ImageTooLargeError,
        EmptyImageError,
        SUPPORTED_FORMATS,
        MAX_IMAGE_SIZE,
    )
    from prosecutor import (
        prosecutor_agent,
        create_prosecutor_agent,
    )
    from defense import (
        defense_attorney_agent,
        create_defense_agent,
    )
    from judge import (
        judge_agent,
        create_judge_agent,
    )
    from certificate import (
        generate_certificate,
        generate_case_number,
        create_certificate_pdf,
    )
    from audio_generator import (
        AudioGenerator,
        AudioResult,
        FullAudioResult,
    )
    from s3_uploader import (
        S3CertificateUploader,
        S3UploadResult,
    )
    from memory_manager import (
        MemoryManager,
        CaseMemoryRecord,
    )

__all__ = [
    # Evidence Analyzer
    "analyze_evidence",
    "validate_image",
    "detect_image_format",
    "InvalidImageFormatError",
    "ImageTooLargeError",
    "EmptyImageError",
    "SUPPORTED_FORMATS",
    "MAX_IMAGE_SIZE",
    # Prosecutor
    "prosecutor_agent",
    "create_prosecutor_agent",
    # Defense Attorney
    "defense_attorney_agent",
    "create_defense_agent",
    # Judge
    "judge_agent",
    "create_judge_agent",
    # Certificate Generator
    "generate_certificate",
    "generate_case_number",
    "create_certificate_pdf",
    # Audio Generator
    "AudioGenerator",
    "AudioResult",
    "FullAudioResult",
    # S3 Uploader
    "S3CertificateUploader",
    "S3UploadResult",
    # Memory Manager
    "MemoryManager",
    "CaseMemoryRecord",
]
