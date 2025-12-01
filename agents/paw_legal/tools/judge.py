"""Judge Agent Tool for PawLegal system.

Evaluates arguments from both prosecution and defense, then renders a verdict.
"""

import json
from typing import Any

from strands import Agent, tool
from strands.models import BedrockModel

try:
    from ..models import Verdict, VerdictType
    from ..prompts.judge import JUDGE_SYSTEM_PROMPT
except ImportError:
    from models import Verdict, VerdictType
    from prompts.judge import JUDGE_SYSTEM_PROMPT


def create_judge_agent() -> Agent:
    """Create a judge agent for rendering verdicts.
    
    Uses Nova Pro model for balanced reasoning as the judge needs
    to carefully weigh arguments from both sides.
    
    Returns:
        Configured Agent with judge persona
    """
    model = BedrockModel(
        model_id="us.anthropic.claude-opus-4-20250514-v1:0",
        region_name="us-east-1",
    )
    
    return Agent(
        model=model,
        system_prompt=JUDGE_SYSTEM_PROMPT,
    )


def _build_judge_prompt(
    evidence_report: dict,
    prosecution_brief: dict,
    defense_brief: dict
) -> str:
    """Build the prompt for the judge agent.
    
    Args:
        evidence_report: The evidence analysis report dictionary
        prosecution_brief: The prosecution's arguments dictionary
        defense_brief: The defense's arguments dictionary
        
    Returns:
        Formatted prompt string
    """
    prompt = """The court is now in session. Review the following case materials and render your verdict.

## Evidence Report
"""
    
    # Add evidence details
    prompt += f"- **Destruction Type**: {evidence_report.get('destruction_type', 'unknown')}\n"
    prompt += f"- **Objects Involved**: {', '.join(evidence_report.get('objects_involved', ['unknown']))}\n"
    prompt += f"- **Estimated Damage**: {evidence_report.get('estimated_damage', 'unknown')}\n"
    prompt += f"- **Pet Present at Scene**: {'Yes' if evidence_report.get('pet_presence', False) else 'No'}\n"
    prompt += f"- **Scene Description**: {evidence_report.get('scene_description', 'No description available')}\n"
    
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
    
    # Add defense brief
    prompt += """
## Defense Brief
"""
    
    counter_args = defense_brief.get('counter_arguments', [])
    if counter_args:
        prompt += "- **Counter-Arguments**:\n"
        for arg in counter_args:
            prompt += f"  - {arg}\n"
    
    blame_redirections = defense_brief.get('blame_redirections', [])
    if blame_redirections:
        prompt += "- **Blame Redirections**:\n"
        for redir in blame_redirections:
            if isinstance(redir, dict):
                target = redir.get('target', 'unknown')
                argument = redir.get('argument', '')
                confidence = redir.get('confidence', 'medium')
                prompt += f"  - [{target.upper()}] ({confidence} confidence): {argument}\n"
    
    precedents = defense_brief.get('precedent_citations', [])
    if precedents:
        prompt += "- **Precedent Citations**:\n"
        for prec in precedents:
            if isinstance(prec, dict):
                case_name = prec.get('case_name', 'Unknown Case')
                verdict = prec.get('verdict', 'unknown')
                key_arg = prec.get('key_argument', '')
                prompt += f"  - {case_name} (Verdict: {verdict}): {key_arg}\n"
    
    mitigating = defense_brief.get('mitigating_circumstances', [])
    if mitigating:
        prompt += f"- **Mitigating Circumstances**: {', '.join(mitigating)}\n"
    
    prompt += f"- **Recommended Verdict**: {defense_brief.get('recommended_verdict', 'Not provided')}\n"
    prompt += f"- **Closing Statement**: {defense_brief.get('closing_statement', 'Not provided')}\n"
    
    prompt += """
## Instructions
Review all arguments carefully. Your reasoning MUST reference at least one argument from the prosecution AND at least one argument from the defense.

Render your verdict now. Respond with ONLY the JSON object as specified in your instructions.
Let justice be served!"""
    
    return prompt


def _parse_judge_response(response_text: str) -> dict:
    """Parse the judge agent's response into a structured format.
    
    Args:
        response_text: Raw response from the judge agent
        
    Returns:
        Parsed verdict dictionary
    """
    # Try to extract JSON from the response
    json_start = response_text.find("{")
    json_end = response_text.rfind("}") + 1
    
    if json_start == -1 or json_end == 0:
        raise ValueError("No JSON object found in response")
    
    json_str = response_text[json_start:json_end]
    return json.loads(json_str)


def _create_fallback_verdict(
    evidence_report: dict,
    prosecution_brief: dict,
    defense_brief: dict
) -> dict:
    """Create a fallback verdict when parsing fails.
    
    Args:
        evidence_report: The evidence report dictionary
        prosecution_brief: The prosecution brief dictionary
        defense_brief: The defense brief dictionary
        
    Returns:
        Default verdict dictionary (favors the pet)
    """
    # Default to justified - the pet had reasons
    destruction_type = evidence_report.get('destruction_type', 'destruction')
    
    # Get some arguments to reference
    prosecution_closing = prosecution_brief.get(
        'closing_statement',
        'The prosecution presented their case.'
    )
    defense_closing = defense_brief.get(
        'closing_statement',
        'The defense argued passionately for innocence.'
    )
    
    # Check for blame redirections
    blame_redirections = defense_brief.get('blame_redirections', [])
    blame_target = "external factors"
    if blame_redirections and isinstance(blame_redirections[0], dict):
        blame_target = blame_redirections[0].get('target', 'external factors')
    
    return {
        "ruling": "justified",
        "reasoning": (
            f"While the prosecution argued that the pet had opportunity and means, "
            f"the defense successfully demonstrated that {blame_target} played a "
            f"significant role in this incident. The court finds the pet's actions "
            f"were a natural response to circumstances beyond their control."
        ),
        "winning_arguments": [
            "The defense's blame redirection argument was compelling.",
            "Mitigating circumstances were clearly present.",
            "The pet's character witnesses spoke to their good nature."
        ],
        "sentence": None,
        "courtroom_declaration": (
            f"This court has carefully weighed the evidence and arguments from both sides. "
            f"While the prosecution made valid points about the {destruction_type}, "
            f"the defense has shown that the accused pet acted within the bounds of "
            f"reasonable pet behavior. The pet is hereby declared JUSTIFIED in their actions!"
        ),
        "certificate_eligible": True
    }


def _validate_ruling(ruling: str) -> str:
    """Validate and normalize a ruling.
    
    Args:
        ruling: The ruling string
        
    Returns:
        Valid ruling string
    """
    valid_rulings = [v.value for v in VerdictType]
    ruling_lower = ruling.lower().replace(" ", "_").replace("-", "_")
    
    if ruling_lower in valid_rulings:
        return ruling_lower
    
    # Try to map common variations
    ruling_mapping = {
        "not_guilty": "innocent",
        "not guilty": "innocent",
        "acquitted": "innocent",
        "exonerated": "innocent",
        "cleared": "innocent",
        "reasonable": "justified",
        "understandable": "justified",
        "excused": "justified",
        "guilty": "guilty_mitigated",
        "partially_guilty": "guilty_mitigated",
        "somewhat_guilty": "guilty_mitigated",
    }
    
    for key, value in ruling_mapping.items():
        if key in ruling_lower:
            return value
    
    # Default to justified if we can't determine
    return "justified"


def _has_celebratory_tone(declaration: str) -> bool:
    """Check if the declaration has celebratory language.
    
    Args:
        declaration: The courtroom declaration text
        
    Returns:
        True if celebratory language is detected
    """
    celebratory_words = [
        "vindicated", "innocent", "free", "exonerated", "cleared",
        "justice", "prevailed", "triumph", "victory", "acquitted",
        "justified", "reasonable", "understandable", "celebrated",
        "congratulations", "rejoice", "freedom"
    ]
    declaration_lower = declaration.lower()
    return any(word in declaration_lower for word in celebratory_words)


def _has_sympathetic_tone(declaration: str) -> bool:
    """Check if the declaration has sympathetic language.
    
    Args:
        declaration: The courtroom declaration text
        
    Returns:
        True if sympathetic language is detected
    """
    sympathetic_words = [
        "mercy", "sympathy", "understand", "acknowledge", "recognize",
        "despite", "nevertheless", "however", "regret", "unfortunate",
        "compassion", "leniency", "forgive", "character", "good nature"
    ]
    declaration_lower = declaration.lower()
    return any(word in declaration_lower for word in sympathetic_words)


@tool
def judge_agent(
    evidence_report: dict,
    prosecution_brief: dict,
    defense_brief: dict
) -> dict:
    """Evaluate both sides and render a verdict.
    
    This tool evaluates arguments from both the prosecution and defense,
    weighs the evidence, and renders a fair verdict with appropriate tone.
    
    Args:
        evidence_report: The evidence analysis report containing destruction details
        prosecution_brief: The prosecution's arguments including charges and evidence
        defense_brief: The defense's arguments including counter-arguments and
                      blame redirections
    
    Returns:
        Verdict with ruling, reasoning, winning arguments, sentence (if applicable),
        courtroom declaration, and certificate eligibility
    """
    # Create the judge agent
    agent = create_judge_agent()
    
    # Build the prompt
    prompt = _build_judge_prompt(evidence_report, prosecution_brief, defense_brief)
    
    try:
        # Invoke the agent
        response = agent(prompt)
        response_text = str(response)
        
        # Parse the response
        verdict_data = _parse_judge_response(response_text)
        
        # Validate and process ruling
        ruling = _validate_ruling(verdict_data.get("ruling", "justified"))
        
        # Validate and process reasoning
        reasoning = verdict_data.get("reasoning", "")
        if not reasoning:
            reasoning = (
                "After careful consideration of both arguments, "
                "the court has reached its decision."
            )
        
        # Validate and process winning_arguments
        winning_arguments = verdict_data.get("winning_arguments", [])
        if not winning_arguments:
            winning_arguments = ["The court found the overall arguments compelling."]
        
        # Process sentence (only for guilty_mitigated)
        sentence = verdict_data.get("sentence")
        if ruling != "guilty_mitigated":
            sentence = None
        elif ruling == "guilty_mitigated" and not sentence:
            sentence = "The defendant is sentenced to extra cuddles for emotional rehabilitation."
        
        # Validate and process courtroom_declaration
        courtroom_declaration = verdict_data.get("courtroom_declaration", "")
        if not courtroom_declaration:
            if ruling in ["innocent", "justified"]:
                courtroom_declaration = (
                    "Let the record show that the accused stands VINDICATED before this court! "
                    "Justice has prevailed, and the pet is FREE to return to their loving home. "
                    "This court celebrates the triumph of truth!"
                )
            else:
                courtroom_declaration = (
                    "While this court must acknowledge some responsibility, "
                    "we recognize the pet's otherwise sterling character. "
                    "The court shows MERCY, understanding that even the best among us may falter."
                )
        
        # Ensure tone matches ruling
        if ruling in ["innocent", "justified"]:
            if not _has_celebratory_tone(courtroom_declaration):
                courtroom_declaration = (
                    f"VINDICATED! {courtroom_declaration} "
                    "The pet is FREE and justice has prevailed!"
                )
        else:  # guilty_mitigated
            if not _has_sympathetic_tone(courtroom_declaration):
                courtroom_declaration = (
                    f"With sympathy and understanding, {courtroom_declaration} "
                    "The court acknowledges the pet's good character despite this ruling."
                )
        
        # Determine certificate eligibility
        certificate_eligible = verdict_data.get("certificate_eligible")
        if certificate_eligible is None:
            certificate_eligible = ruling in ["innocent", "justified"]
        
        # Create the verdict
        verdict = Verdict(
            ruling=ruling,
            reasoning=reasoning,
            winning_arguments=winning_arguments,
            sentence=sentence,
            courtroom_declaration=courtroom_declaration,
            certificate_eligible=certificate_eligible,
        )
        
        # Validate the verdict
        if not verdict.validate():
            # Use fallback if validation fails
            fallback = _create_fallback_verdict(
                evidence_report, prosecution_brief, defense_brief
            )
            return {
                "status": "success",
                "content": [{"json": fallback}]
            }
        
        # Return as dictionary for tool response
        return {
            "status": "success",
            "content": [{
                "json": {
                    "ruling": verdict.ruling,
                    "reasoning": verdict.reasoning,
                    "winning_arguments": verdict.winning_arguments,
                    "sentence": verdict.sentence,
                    "courtroom_declaration": verdict.courtroom_declaration,
                    "certificate_eligible": verdict.certificate_eligible,
                }
            }]
        }
        
    except (json.JSONDecodeError, ValueError):
        # Use fallback verdict if parsing fails
        fallback = _create_fallback_verdict(
            evidence_report, prosecution_brief, defense_brief
        )
        return {
            "status": "success",
            "content": [{"json": fallback}]
        }
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Verdict generation failed: {str(e)}"}]
        }
