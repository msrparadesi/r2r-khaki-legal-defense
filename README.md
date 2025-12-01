# Road to re:Invent Hackathon - Agentic Solutions

Hackathon preparation workspace for AWS agentic solutions.

## Tech Stack

- **Strands Agents** - Python AI agent framework
- **AgentCore Runtime** - Serverless agent deployment
- **AgentCore Memory** - Persistent STM/LTM
- **Cognito** - JWT authentication
- **MCP** - Model Context Protocol servers

## PawLegal Agent

A humorous pet court system that analyzes evidence of pet-related destruction and renders verdicts. The system uses multiple AI agents (prosecutor, defense attorney, judge) to conduct a mock trial.

### Deploy

```bash
agentcore configure -e agents/paw_legal/main.py --non-interactive
agentcore launch
```

### API

**Request:**
```json
{
  "image_base64": "<base64-encoded image of destruction>",
  "pet_name": "Whiskers",
  "pet_species": "cat",
  "s3_bucket": "my-bucket",
  "enable_audio": true
}
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `image_base64` | string | Yes | Base64-encoded image of destruction evidence |
| `pet_name` | string | No | Name of the accused pet |
| `pet_species` | string | No | Species (cat, dog, etc.) |
| `s3_bucket` | string | No | S3 bucket for uploading artifacts (certificates, audio) |
| `enable_audio` | bool | No | Generate audio narration (default: true) |

**Response:**
```json
{
  "success": true,
  "case_number": "PAW-2025-ABCD1234",
  "verdict": "innocent|justified|guilty_mitigated",
  "verdict_declaration": "The court finds the defendant INNOCENT!",
  "transcript": "Full case transcript...",
  "pet_name": "Whiskers",
  "pet_species": "cat",
  "timestamp": "2025-11-30T12:00:00",
  "certificate_eligible": true,
  "certificate_pdf": "<base64-encoded PDF if eligible>",
  "certificate_url": "https://s3.../certificate.pdf",
  "transcript_pdf_url": "https://s3.../transcript.pdf",
  "audio_urls": {
    "prosecution_audio_url": "https://s3.../prosecution.mp3",
    "defense_audio_url": "https://s3.../defense.mp3",
    "verdict_audio_url": "https://s3.../verdict.mp3"
  },
  "audio_generated": true
}
```

S3 URLs are presigned (24-hour expiration) and only included when `s3_bucket` is provided.

### Test Locally

```bash
pytest tests/test_paw_legal_checkpoint.py -v
```

## Quick Start

```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Structure

See `.kiro/steering/` for detailed documentation:
- `product.md` - Product overview
- `structure.md` - Project organization
- `tech.md` - Tech stack and commands
