"""Prosecutor Agent Tool for PawLegal system.

Builds prosecution cases against accused pets based on evidence reports.
"""

import json
from typing import Any

from strands import Agent, tool
from strands.models import BedrockModel

try:
    from ..models import ProsecutionBrief
    from ..prompts.prosecutor import PROSECUTOR_SYSTEM_PROMPT
except ImportError:
    from models import ProsecutionBrief
    from prompts.prosecutor import PROSECUTOR_SYSTEM_PROMPT


def create_prosecutor_agent() -> Agent:
    """Create a prosecutor agent for building cases against pets.
    
    Uses Nova Lite model for cost efficiency as prosecution arguments
    don't require the most complex reasoning.
    
    Returns:
        Configured Agent with prosecutor persona
    """
    model = BedrockModel(
        model_id="us.anthropic.claude-opus-4-20250514-v1:0",
        region_name="us-east-1",
    )
    
    return Agent(
        model=model,
        system_prompt=PROSECUTOR_SYSTEM_PROMPT,
    )


def _build_prosecution_prompt(evidence_report: dict) -> str:
    """Build the prompt for the prosecutor agent.
    
    Args:
        evidence_report: The evidence analysis report dictionary
        
    Returns:
        Formatted prompt string
    """
    prompt = """Based on the following evidence report, build your prosecution case against the accused pet.

## Evidence Report
"""
    
    # Add evidence details
    prompt += f"- **Destruction Type**: {evidence_report.get('destruction_type', 'unknown')}\n"
    prompt += f"- **Objects Involved**: {', '.join(evidence_report.get('objects_involved', ['unknown']))}\n"
    prompt += f"- **Estimated Damage**: {evidence_report.get('estimated_damage', 'unknown')}\n"
    prompt += f"- **Pet Present at Scene**: {'Yes' if evidence_report.get('pet_presence', False) else 'No'}\n"
    prompt += f"- **Scene Description**: {evidence_report.get('scene_description', 'No description available')}\n"
    
    aggravating = evidence_report.get('aggravating_factors', [])
    if aggravating:
        prompt += f"- **Aggravating Factors**: {', '.join(aggravating)}\n"
    
    mitigating = evidence_report.get('mitigating_factors', [])
    if mitigating:
        prompt += f"- **Mitigating Factors**: {', '.join(mitigating)}\n"
    
    prompt += """
Now build your prosecution case. Respond with ONLY the JSON object as specified in your instructions.
Be dramatic, reference the specific evidence, and seek justice!"""
    
    return prompt


def _parse_prosecution_response(response_text: str) -> dict:
    """Parse the prosecutor agent's response into a structured format.
    
    Args:
        response_text: Raw response from the prosecutor agent
        
    Returns:
        Parsed prosecution brief dictionary
    """
    # Try to extract JSON from the response
    json_start = response_text.find("{")
    json_end = response_text.rfind("}") + 1
    
    if json_start == -1 or json_end == 0:
        raise ValueError("No JSON object found in response")
    
    json_str = response_text[json_start:json_end]
    return json.loads(json_str)


def _create_fallback_brief(evidence_report: dict) -> dict:
    """Create a fallback prosecution brief when parsing fails.
    
    Args:
        evidence_report: The evidence report dictionary
        
    Returns:
        Default prosecution brief dictionary
    """
    destruction_type = evidence_report.get('destruction_type', 'destruction')
    objects = evidence_report.get('objects_involved', ['household item'])
    
    return {
        "charges": [
            f"Willful Destruction of Property ({destruction_type})",
            "Reckless Disregard for Household Order"
        ],
        "opportunity_argument": "The accused pet had unsupervised access to the scene, providing ample opportunity to commit the alleged destruction.",
        "motive_argument": "The pet's natural instincts and curiosity provided clear motive for investigating and ultimately destroying the items in question.",
        "means_argument": f"The accused possesses the physical capabilities (paws, teeth, body weight) necessary to cause the observed {destruction_type} of {', '.join(objects)}.",
        "evidence_citations": [
            f"Destruction type: {destruction_type}",
            f"Objects involved: {', '.join(objects)}",
            f"Damage level: {evidence_report.get('estimated_damage', 'moderate')}"
        ],
        "recommended_verdict": "guilty_mitigated",
        "closing_statement": "The evidence speaks for itself, Your Honor! The accused had opportunity, motive, and means. Justice demands accountability!"
    }


@tool
def prosecutor_agent(evidence_report: dict) -> dict:
    """Generate prosecution arguments against the accused pet.
    
    This tool creates a dramatic prosecution case based on the evidence report,
    establishing the pet's opportunity, motive, and means to commit the destruction.
    
    Args:
        evidence_report: The evidence analysis report containing destruction details,
                        objects involved, damage assessment, and scene description
    
    Returns:
        Prosecution brief with charges, arguments, evidence citations, and closing statement
    """
    # Create the prosecutor agent
    agent = create_prosecutor_agent()
    
    # Build the prompt
    prompt = _build_prosecution_prompt(evidence_report)
    
    try:
        # Invoke the agent
        response = agent(prompt)
        response_text = str(response)
        
        # Parse the response
        brief_data = _parse_prosecution_response(response_text)
        
        # Validate required fields and provide defaults if missing
        charges = brief_data.get("charges", [])
        if not charges:
            charges = ["Willful Destruction of Property"]
        
        opportunity = brief_data.get("opportunity_argument", "")
        if not opportunity:
            opportunity = "The accused had unsupervised access to the scene."
        
        motive = brief_data.get("motive_argument", "")
        if not motive:
            motive = "Natural instincts drove the accused to commit this act."
        
        means = brief_data.get("means_argument", "")
        if not means:
            means = "The accused possesses the physical capabilities to cause this destruction."
        
        citations = brief_data.get("evidence_citations", [])
        if not citations:
            citations = [f"Destruction type: {evidence_report.get('destruction_type', 'unknown')}"]
        
        verdict = brief_data.get("recommended_verdict", "guilty_mitigated")
        if verdict not in ["guilty", "guilty_mitigated"]:
            verdict = "guilty_mitigated"
        
        closing = brief_data.get("closing_statement", "")
        if not closing:
            closing = "The evidence speaks for itself, Your Honor! Justice demands accountability!"
        
        # Create the prosecution brief
        prosecution_brief = ProsecutionBrief(
            charges=charges,
            opportunity_argument=opportunity,
            motive_argument=motive,
            means_argument=means,
            evidence_citations=citations,
            recommended_verdict=verdict,
            closing_statement=closing,
        )
        
        # Validate the brief
        if not prosecution_brief.validate():
            # Use fallback if validation fails
            fallback = _create_fallback_brief(evidence_report)
            return {
                "status": "success",
                "content": [{"json": fallback}]
            }
        
        # Return as dictionary for tool response
        return {
            "status": "success",
            "content": [{
                "json": {
                    "charges": prosecution_brief.charges,
                    "opportunity_argument": prosecution_brief.opportunity_argument,
                    "motive_argument": prosecution_brief.motive_argument,
                    "means_argument": prosecution_brief.means_argument,
                    "evidence_citations": prosecution_brief.evidence_citations,
                    "recommended_verdict": prosecution_brief.recommended_verdict,
                    "closing_statement": prosecution_brief.closing_statement,
                }
            }]
        }
        
    except (json.JSONDecodeError, ValueError):
        # Use fallback brief if parsing fails
        fallback = _create_fallback_brief(evidence_report)
        return {
            "status": "success",
            "content": [{"json": fallback}]
        }
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Prosecution case generation failed: {str(e)}"}]
        }
