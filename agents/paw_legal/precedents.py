"""Precedent database for PawLegal system.

Contains famous pet destruction cases used to support legal arguments.
"""

from strands import tool
from typing import Optional

try:
    from .models import PrecedentCase, DestructionType
except ImportError:
    from models import PrecedentCase, DestructionType


# Famous pet destruction cases - the PawLegal Precedent Database
PRECEDENT_DATABASE: list[PrecedentCase] = [
    PrecedentCase(
        case_name="Whiskers v. The Ming Vase",
        year=2019,
        species="cat",
        destruction_type="knocked_over",
        verdict="innocent",
        summary="Cat acquitted after defense proved vase was precariously placed on edge of shelf",
        key_argument="Gravitational inevitability defense - the vase was destined to fall"
    ),
    PrecedentCase(
        case_name="Sir Barksalot v. The Leather Couch",
        year=2021,
        species="dog",
        destruction_type="chewed",
        verdict="justified",
        summary="Golden Retriever justified in chewing couch corner due to owner's 12-hour absence",
        key_argument="Separation anxiety is a medical condition, not criminal intent"
    ),
    PrecedentCase(
        case_name="Princess Fluffington v. The Christmas Tree",
        year=2020,
        species="cat",
        destruction_type="knocked_over",
        verdict="innocent",
        summary="Persian cat found innocent of toppling 7-foot Christmas tree",
        key_argument="The tree was an invasive species in the cat's established territory"
    ),
    PrecedentCase(
        case_name="Biscuit v. The Toilet Paper Roll",
        year=2018,
        species="cat",
        destruction_type="torn",
        verdict="justified",
        summary="Tabby cat justified in unrolling entire toilet paper roll across bathroom",
        key_argument="Owner negligence - bathroom door was left open, creating irresistible temptation"
    ),
    PrecedentCase(
        case_name="Duke v. The Homework Assignment",
        year=2017,
        species="dog",
        destruction_type="chewed",
        verdict="innocent",
        summary="Labrador acquitted of eating child's homework after expert testimony on paper texture",
        key_argument="The homework was placed at snout-level, constituting entrapment"
    ),
    PrecedentCase(
        case_name="Mittens v. The Houseplant Collection",
        year=2022,
        species="cat",
        destruction_type="knocked_over",
        verdict="justified",
        summary="Maine Coon justified in knocking over 5 potted plants from windowsill",
        key_argument="Plants were blocking prime sunbathing real estate - self-defense of comfort"
    ),
    PrecedentCase(
        case_name="Thunderpaws v. The Blinds",
        year=2019,
        species="cat",
        destruction_type="scratched",
        verdict="innocent",
        summary="Orange tabby found innocent of destroying venetian blinds",
        key_argument="Bird watching is a constitutionally protected feline activity"
    ),
    PrecedentCase(
        case_name="Captain Woofsworth v. The Garden",
        year=2020,
        species="dog",
        destruction_type="dislodged",
        verdict="justified",
        summary="Beagle justified in excavating entire flower bed",
        key_argument="Instinctual archaeological research - the dog sensed buried treasure (a tennis ball)"
    ),
    PrecedentCase(
        case_name="Shadow v. The Water Glass",
        year=2021,
        species="cat",
        destruction_type="spilled",
        verdict="innocent",
        summary="Black cat acquitted of deliberately pushing water glass off table",
        key_argument="Scientific inquiry defense - testing the laws of physics is educational"
    ),
    PrecedentCase(
        case_name="Buddy v. The Couch Cushions",
        year=2018,
        species="dog",
        destruction_type="torn",
        verdict="justified",
        summary="Pit Bull justified in disemboweling couch cushions during thunderstorm",
        key_argument="Thunder-induced PTSD - the cushions were perceived as threats"
    ),
    PrecedentCase(
        case_name="Mr. Whiskerface v. The Curtains",
        year=2023,
        species="cat",
        destruction_type="scratched",
        verdict="innocent",
        summary="Siamese cat found innocent of shredding living room curtains",
        key_argument="Curtains were moving suspiciously - reasonable feline response to perceived intruder"
    ),
    PrecedentCase(
        case_name="Bella v. The Shoe Collection",
        year=2019,
        species="dog",
        destruction_type="chewed",
        verdict="justified",
        summary="Corgi justified in chewing through 3 pairs of designer shoes",
        key_argument="Shoes retained owner's scent - chewing was an act of love and missing"
    ),
]


@tool
def query_precedents(
    destruction_type: str,
    species: Optional[str] = None
) -> list[dict]:
    """
    Query the precedent database for relevant famous pet destruction cases.
    
    Args:
        destruction_type: Type of destruction to filter by (e.g., "knocked_over", "chewed", "scratched")
        species: Optional species to filter by (e.g., "cat", "dog")
    
    Returns:
        List of relevant precedent cases matching the query criteria
    """
    results = []
    
    for case in PRECEDENT_DATABASE:
        # Filter by destruction_type
        if case.destruction_type != destruction_type:
            continue
        
        # Filter by species if provided
        if species is not None and case.species.lower() != species.lower():
            continue
        
        # Convert to dict for tool return
        results.append({
            "case_name": case.case_name,
            "year": case.year,
            "species": case.species,
            "destruction_type": case.destruction_type,
            "verdict": case.verdict,
            "summary": case.summary,
            "key_argument": case.key_argument
        })
    
    return results


def get_all_precedents() -> list[PrecedentCase]:
    """Return all precedent cases in the database."""
    return PRECEDENT_DATABASE.copy()
