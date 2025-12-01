"""Defense Attorney Agent Tool for PawLegal system.

Builds defense cases for accused pets with blame redirection and precedent citations.
"""

import json
from typing import Any

from strands import Agent, tool
from strands.models import BedrockModel

try:
    from ..models import DefenseBrief, BlameRedirection, PrecedentCase, BlameTarget
    from ..prompts.defense import DEFENSE_ATTORNEY_SYSTEM_PROMPT
    from ..precedents import query_precedents
except ImportError:
    from models import DefenseBrief, BlameRedirection, PrecedentCase, BlameTarget
    from prompts.defense import DEFENSE_ATTORNEY_SYSTEM_PROMPT
    from precedents import query_precedents


def create_defense_agent() -> Agent:
    """Create a defense attorney agent for building pet defense cases.
    
    Uses Nova Pro model for complex reasoning as defense arguments
    require sophisticated blame redirection and precedent analysis.
    
    Returns:
        Configured Agent with defense attorney persona and precedent query tool
    """
    model = BedrockModel(
        model_id="us.anthropic.claude-opus-4-20250514-v1:0",
        region_name="us-east-1",
    )
    
    return Agent(
        model=model,
        system_prompt=DEFENSE_ATTORNEY_SYSTEM_PROMPT,
        tools=[query_precedents],
    )


def _build_defense_prompt(evidence_report: dict, prosecution_brief: dict) -> str:
    """Build the prompt for the defense attorney agent.
    
    Args:
        evidence_report: The evidence analysis report dictionary
        prosecution_brief: The prosecution's arguments dictionary
        
    Returns:
        Formatted prompt string
    """
    prompt = """Build your defense case for the accused pet based on the following evidence and prosecution arguments.

## Evidence Report
"""
    
    # Add evidence details
    prompt += f"- **Destruction Type**: {evidence_report.get('destruction_type', 'unknown')}\n"
    prompt += f"- **Objects Involved**: {', '.join(evidence_report.get('objects_involved', ['unknown']))}\n"
    prompt += f"- **Estimated Damage**: {evidence_report.get('estimated_damage', 'unknown')}\n"
    prompt += f"- **Pet Present at Scene**: {'Yes' if evidence_report.get('pet_presence', False) else 'No'}\n"
    prompt += f"- **Scene Description**: {evidence_report.get('scene_description', 'No description available')}\n"

    mitigating = evidence_report.get('mitigating_factors', [])
    if mitigating:
        prompt += f"- **Mitigating Factors**: {', '.join(mitigating)}\n"
    
    # Add prosecution brief
    prompt += """
## Prosecution Brief
"""
    
    charges = prosecution_brief.get('charges', [])
    if charges:
        prompt += f"- **Charges**: {', '.join(charges)}\n"
    
    prompt += f"- **Opportunity Argument**: {prosecution_brief.get('opportunity_argument', 'Not provided')}\n"
    prompt += f"- **Motive Argument**: {prosecution_brief.get('motive_argument', 'Not provided')}\n"
    prompt += f"- **Means Argument**: {prosecution_brief.get('means_argument', 'Not provided')}\n"
    
    citations = prosecution_brief.get('evidence_citations', [])
    if citations:
        prompt += f"- **Evidence Citations**: {', '.join(citations)}\n"
    
    prompt += f"- **Recommended Verdict**: {prosecution_brief.get('recommended_verdict', 'Not provided')}\n"
    prompt += f"- **Closing Statement**: {prosecution_brief.get('closing_statement', 'Not provided')}\n"
    
    # Instructions
    destruction_type = evidence_report.get('destruction_type', 'unknown')
    prompt += f"""
## Instructions
1. First, use the query_precedents tool to find relevant cases for destruction_type="{destruction_type}"
2. Build counter-arguments for EACH prosecution point
3. Create at least ONE blame redirection with a valid target
4. Include the precedent cases you found in your response
5. Respond with ONLY the JSON object as specified in your instructions

Be passionate! Your client's freedom depends on you!"""
    
    return prompt


def _parse_defense_response(response_text: str) -> dict:
    """Parse the defense attorney agent's response into a structured format.
    
    Args:
        response_text: Raw response from the defense attorney agent
        
    Returns:
        Parsed defense brief dictionary
    """
    # Try to extract JSON from the response
    json_start = response_text.find("{")
    json_end = response_text.rfind("}") + 1
    
    if json_start == -1 or json_end == 0:
        raise ValueError("No JSON object found in response")
    
    json_str = response_text[json_start:json_end]
    return json.loads(json_str)


def _create_fallback_brief(evidence_report: dict, prosecution_brief: dict) -> dict:
    """Create a fallback defense brief when parsing fails.
    
    Args:
        evidence_report: The evidence report dictionary
        prosecution_brief: The prosecution brief dictionary
        
    Returns:
        Default defense brief dictionary
    """
    destruction_type = evidence_report.get('destruction_type', 'destruction')
    objects = evidence_report.get('objects_involved', ['household item'])
    
    # Create counter-arguments for each charge
    charges = prosecution_brief.get('charges', ['Destruction of property'])
    counter_arguments = []
    for charge in charges:
        counter_arguments.append(
            f"The defense categorically denies the charge of '{charge}'. "
            "The evidence is circumstantial at best."
        )
    
    # Add counter-arguments for prosecution points
    counter_arguments.extend([
        "The prosecution's opportunity argument fails to account for other household members.",
        "The alleged motive is pure speculation without concrete evidence.",
        "The means argument assumes capabilities without expert testimony."
    ])
    
    return {
        "counter_arguments": counter_arguments,
        "blame_redirections": [
            {
                "target": "gravity",
                "argument": f"Your Honor, the laws of physics are the true culprit! "
                           f"The {', '.join(objects)} was in an unstable position, "
                           "and gravity merely did what gravity does.",
                "confidence": "high"
            },
            {
                "target": "owner_negligence",
                "argument": "The owner failed to properly secure the item in question. "
                           "My client cannot be held responsible for human oversight.",
                "confidence": "medium"
            }
        ],
        "precedent_citations": [],
        "character_witnesses": [
            "The pet has been a loyal companion for years with no prior incidents.",
            "Neighbors describe the pet as friendly and well-behaved.",
            "The pet provides emotional support and unconditional love to the household."
        ],
        "mitigating_circumstances": [
            "The pet was acting on natural instincts.",
            "No malicious intent can be proven.",
            "The pet shows remorse through affectionate behavior."
        ],
        "recommended_verdict": "innocent",
        "closing_statement": "Your Honor, my client is INNOCENT! The evidence shows nothing "
                           "more than a pet being a pet. I urge you to see past the prosecution's "
                           "theatrical accusations and deliver justice!"
    }


def _validate_blame_target(target: str) -> str:
    """Validate and normalize a blame target.
    
    Args:
        target: The blame target string
        
    Returns:
        Valid blame target string
    """
    valid_targets = [t.value for t in BlameTarget]
    target_lower = target.lower().replace(" ", "_").replace("-", "_")
    
    if target_lower in valid_targets:
        return target_lower
    
    # Try to map common variations
    target_mapping = {
        "physics": "gravity",
        "gravitational": "gravity",
        "owner": "owner_negligence",
        "negligence": "owner_negligence",
        "human_error": "owner_negligence",
        "environment": "environmental_trigger",
        "trigger": "environmental_trigger",
        "noise": "environmental_trigger",
        "natural": "instinct",
        "instincts": "instinct",
        "evolutionary": "instinct",
        "unstable": "object_instability",
        "structural": "object_instability",
        "defective": "object_instability",
        "other": "third_party",
        "someone_else": "third_party",
        "intruder": "third_party",
    }
    
    for key, value in target_mapping.items():
        if key in target_lower:
            return value
    
    # Default to gravity if we can't determine
    return "gravity"


@tool
def defense_attorney_agent(evidence_report: dict, prosecution_brief: dict) -> dict:
    """Generate defense arguments for the accused pet.
    
    This tool creates a passionate defense case based on the evidence report
    and prosecution brief, including blame redirection strategies and
    precedent citations from famous pet destruction cases.
    
    Args:
        evidence_report: The evidence analysis report containing destruction details,
                        objects involved, damage assessment, and scene description
        prosecution_brief: The prosecution's arguments including charges,
                          opportunity/motive/means arguments, and evidence citations
    
    Returns:
        Defense brief with counter-arguments, blame redirections, precedent citations,
        character witnesses, mitigating circumstances, and closing statement
    """
    # Create the defense attorney agent
    agent = create_defense_agent()
    
    # Build the prompt
    prompt = _build_defense_prompt(evidence_report, prosecution_brief)
    
    try:
        # Invoke the agent
        response = agent(prompt)
        response_text = str(response)
        
        # Parse the response
        brief_data = _parse_defense_response(response_text)
        
        # Validate and process counter_arguments
        counter_arguments = brief_data.get("counter_arguments", [])
        if not counter_arguments:
            charges = prosecution_brief.get('charges', ['Destruction of property'])
            counter_arguments = [
                f"The defense denies the charge of '{charge}'." for charge in charges
            ]
        
        # Validate and process blame_redirections
        raw_redirections = brief_data.get("blame_redirections", [])
        blame_redirections = []
        
        for redir in raw_redirections:
            if isinstance(redir, dict):
                target = _validate_blame_target(redir.get("target", "gravity"))
                argument = redir.get("argument", "The true culprit lies elsewhere.")
                confidence = redir.get("confidence", "medium")
                if confidence not in ["high", "medium", "low"]:
                    confidence = "medium"
                
                blame_redirections.append(BlameRedirection(
                    target=target,
                    argument=argument,
                    confidence=confidence
                ))
        
        # Ensure at least one blame redirection
        if not blame_redirections:
            blame_redirections.append(BlameRedirection(
                target="gravity",
                argument="Your Honor, the laws of physics are the true culprit here!",
                confidence="high"
            ))
        
        # Validate and process precedent_citations
        raw_precedents = brief_data.get("precedent_citations", [])
        precedent_citations = []
        
        for prec in raw_precedents:
            if isinstance(prec, dict):
                try:
                    precedent = PrecedentCase(
                        case_name=prec.get("case_name", "Unknown Case"),
                        year=int(prec.get("year", 2020)),
                        species=prec.get("species", "unknown"),
                        destruction_type=prec.get("destruction_type", "unknown"),
                        verdict=prec.get("verdict", "innocent"),
                        summary=prec.get("summary", ""),
                        key_argument=prec.get("key_argument", "")
                    )
                    precedent_citations.append(precedent)
                except (ValueError, TypeError):
                    continue
        
        # Process character_witnesses
        character_witnesses = brief_data.get("character_witnesses", [])
        if not character_witnesses:
            character_witnesses = [
                "The pet has been a loyal and loving companion.",
                "No prior incidents of this nature have been reported."
            ]
        
        # Process mitigating_circumstances
        mitigating_circumstances = brief_data.get("mitigating_circumstances", [])
        if not mitigating_circumstances:
            mitigating_circumstances = [
                "The pet was acting on natural instincts.",
                "No malicious intent can be proven."
            ]
        
        # Process recommended_verdict
        recommended_verdict = brief_data.get("recommended_verdict", "innocent")
        if recommended_verdict not in ["innocent", "justified"]:
            recommended_verdict = "innocent"
        
        # Process closing_statement
        closing_statement = brief_data.get("closing_statement", "")
        if not closing_statement:
            closing_statement = ("Your Honor, my client is INNOCENT! "
                               "I urge you to see past the prosecution's accusations "
                               "and deliver true justice!")
        
        # Create the defense brief
        defense_brief = DefenseBrief(
            counter_arguments=counter_arguments,
            blame_redirections=blame_redirections,
            precedent_citations=precedent_citations,
            character_witnesses=character_witnesses,
            mitigating_circumstances=mitigating_circumstances,
            recommended_verdict=recommended_verdict,
            closing_statement=closing_statement,
        )
        
        # Validate the brief
        if not defense_brief.validate():
            # Use fallback if validation fails
            fallback = _create_fallback_brief(evidence_report, prosecution_brief)
            return {
                "status": "success",
                "content": [{"json": fallback}]
            }
        
        # Convert to dictionary for tool response
        return {
            "status": "success",
            "content": [{
                "json": {
                    "counter_arguments": defense_brief.counter_arguments,
                    "blame_redirections": [
                        {
                            "target": br.target,
                            "argument": br.argument,
                            "confidence": br.confidence
                        }
                        for br in defense_brief.blame_redirections
                    ],
                    "precedent_citations": [
                        {
                            "case_name": pc.case_name,
                            "year": pc.year,
                            "species": pc.species,
                            "destruction_type": pc.destruction_type,
                            "verdict": pc.verdict,
                            "summary": pc.summary,
                            "key_argument": pc.key_argument
                        }
                        for pc in defense_brief.precedent_citations
                    ],
                    "character_witnesses": defense_brief.character_witnesses,
                    "mitigating_circumstances": defense_brief.mitigating_circumstances,
                    "recommended_verdict": defense_brief.recommended_verdict,
                    "closing_statement": defense_brief.closing_statement,
                }
            }]
        }
        
    except (json.JSONDecodeError, ValueError):
        # Use fallback brief if parsing fails
        fallback = _create_fallback_brief(evidence_report, prosecution_brief)
        return {
            "status": "success",
            "content": [{"json": fallback}]
        }
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Defense case generation failed: {str(e)}"}]
        }
