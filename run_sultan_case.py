"""Run PawLegal case for Sultan using saddog.png"""
import sys
sys.path.insert(0, '.')

from agents.paw_legal.agent import PawLegalOrchestrator

def main():
    # Load the image
    with open("agents/paw_legal/saddog.png", "rb") as f:
        image_data = f.read()
    
    print("🐕 Starting PawLegal case for Sultan...")
    print("=" * 60)
    
    orchestrator = PawLegalOrchestrator(enable_audio=True, s3_bucket="legalpetdv")
    result = orchestrator.process_case(
        image_data=image_data,
        pet_name="Sultan",
        pet_species="dog"
    )
    
    print(result.transcript)
    
    if result.certificate_pdf:
        with open("sultan_certificate.pdf", "wb") as f:
            f.write(result.certificate_pdf)
        print("\n✅ Certificate saved to sultan_certificate.pdf")
    
    # Save audio files if generated
    if result.audio_files and result.audio_files.has_audio():
        print("\n🔊 Audio files generated:")
        if result.audio_files.prosecution_audio:
            with open("sultan_prosecution.mp3", "wb") as f:
                f.write(result.audio_files.prosecution_audio)
            print("  ✅ sultan_prosecution.mp3")
        if result.audio_files.defense_audio:
            with open("sultan_defense.mp3", "wb") as f:
                f.write(result.audio_files.defense_audio)
            print("  ✅ sultan_defense.mp3")
        if result.audio_files.verdict_audio:
            with open("sultan_verdict.mp3", "wb") as f:
                f.write(result.audio_files.verdict_audio)
            print("  ✅ sultan_verdict.mp3")
    else:
        print("\n⚠️ No audio files generated")
    
    print(f"\n🏛️ Verdict: {result.verdict.ruling.upper()}")

if __name__ == "__main__":
    main()
