"""Memory Manager for PawLegal system using AgentCore Memory.

Provides case storage and retrieval using AgentCore Memory's semantic search
capabilities for building precedent databases and tracking pet case history.
"""

import json
import logging
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional

try:
    from ..models import CaseResult, PrecedentCase
    from ..precedents import PRECEDENT_DATABASE
except ImportError:
    from models import CaseResult, PrecedentCase
    from precedents import PRECEDENT_DATABASE

logger = logging.getLogger(__name__)


@dataclass
class CaseMemoryRecord:
    """Case record for AgentCore Memory storage."""
    case_number: str
    pet_name: Optional[str]
    pet_species: Optional[str]
    destruction_type: str
    verdict: str
    key_arguments: list[str]
    timestamp: str
    summary: str

    def to_dict(self) -> dict:
        """Convert to dictionary for storage."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "CaseMemoryRecord":
        """Create from dictionary."""
        return cls(
            case_number=data.get("case_number", ""),
            pet_name=data.get("pet_name"),
            pet_species=data.get("pet_species"),
            destruction_type=data.get("destruction_type", ""),
            verdict=data.get("verdict", ""),
            key_arguments=data.get("key_arguments", []),
            timestamp=data.get("timestamp", ""),
            summary=data.get("summary", ""),
        )



class MemoryManager:
    """Manages case history using AgentCore Memory.
    
    Provides semantic storage and retrieval of case records for building
    precedent databases and tracking pet case history. Falls back to
    static PRECEDENT_DATABASE when AgentCore Memory is unavailable.
    """

    def __init__(
        self,
        memory_id: str,
        region_name: str = "us-east-1",
        actor_id: str = "paw_legal_system",
    ):
        """Initialize the MemoryManager.
        
        Args:
            memory_id: The AgentCore Memory resource ID
            region_name: AWS region for the memory service
            actor_id: Actor ID for memory sessions
        """
        self.memory_id = memory_id
        self.region_name = region_name
        self.actor_id = actor_id
        self._session_manager = None
        self._session = None
        self._initialized = False

    def _initialize_memory(self) -> bool:
        """Initialize the AgentCore Memory session manager.
        
        Returns:
            True if initialization succeeded, False otherwise
        """
        if self._initialized:
            return self._session_manager is not None

        try:
            from bedrock_agentcore.memory.session import MemorySessionManager
            
            self._session_manager = MemorySessionManager(
                memory_id=self.memory_id,
                region_name=self.region_name,
            )
            self._initialized = True
            logger.info(f"AgentCore Memory initialized with memory_id: {self.memory_id}")
            return True
        except ImportError:
            logger.warning(
                "bedrock_agentcore.memory not available. "
                "Falling back to static precedent database."
            )
            self._initialized = True
            return False
        except Exception as e:
            logger.warning(
                f"Failed to initialize AgentCore Memory: {e}. "
                "Falling back to static precedent database."
            )
            self._initialized = True
            return False

    def _get_or_create_session(self, session_id: Optional[str] = None):
        """Get or create a memory session.
        
        Args:
            session_id: Optional session ID, generates one if not provided
            
        Returns:
            Memory session or None if unavailable
        """
        if not self._initialize_memory():
            return None

        if self._session is not None:
            return self._session

        try:
            if session_id is None:
                session_id = f"paw_legal_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            self._session = self._session_manager.create_memory_session(
                actor_id=self.actor_id,
                session_id=session_id,
            )
            return self._session
        except Exception as e:
            logger.warning(f"Failed to create memory session: {e}")
            return None


    def _case_result_to_memory_record(self, case_result: CaseResult) -> CaseMemoryRecord:
        """Convert a CaseResult to a CaseMemoryRecord for storage.
        
        Args:
            case_result: The completed case result
            
        Returns:
            CaseMemoryRecord ready for storage
        """
        # Extract key arguments from defense brief
        key_arguments = []
        if case_result.defense_brief:
            key_arguments.extend(case_result.defense_brief.counter_arguments[:3])
            for br in case_result.defense_brief.blame_redirections[:2]:
                key_arguments.append(br.argument)

        # Build summary
        summary = (
            f"Case {case_result.case_number}: "
            f"{case_result.pet_name or 'Unknown pet'} "
            f"({case_result.pet_species or 'unknown species'}) "
            f"charged with {case_result.evidence_report.destruction_type}. "
            f"Verdict: {case_result.verdict.ruling}. "
            f"{case_result.verdict.reasoning[:200]}"
        )

        return CaseMemoryRecord(
            case_number=case_result.case_number,
            pet_name=case_result.pet_name,
            pet_species=case_result.pet_species,
            destruction_type=case_result.evidence_report.destruction_type,
            verdict=case_result.verdict.ruling,
            key_arguments=key_arguments,
            timestamp=case_result.timestamp.isoformat(),
            summary=summary,
        )

    def store_case(self, case_result: CaseResult) -> Optional[str]:
        """Store a completed case in AgentCore Memory long-term storage.
        
        Converts the case result to a memory record and stores it with
        semantic indexing on destruction_type, species, and verdict.
        
        Args:
            case_result: The completed case result to store
            
        Returns:
            The stored case ID, or None if storage failed
        """
        session = self._get_or_create_session()
        if session is None:
            logger.warning("Memory session unavailable, case not stored")
            return None

        try:
            from bedrock_agentcore.memory.constants import ConversationalMessage, MessageRole
            
            # Convert case to memory record
            record = self._case_result_to_memory_record(case_result)
            
            # Create a semantic message for storage
            # Format the content for semantic search indexing
            content = json.dumps({
                "type": "case_record",
                "case_number": record.case_number,
                "pet_name": record.pet_name,
                "pet_species": record.pet_species,
                "destruction_type": record.destruction_type,
                "verdict": record.verdict,
                "key_arguments": record.key_arguments,
                "timestamp": record.timestamp,
                "summary": record.summary,
            })
            
            # Store as a conversational message for semantic indexing
            message = ConversationalMessage(content, MessageRole.ASSISTANT)
            session.add_turns(messages=[message])
            
            logger.info(f"Stored case {record.case_number} in AgentCore Memory")
            return record.case_number
            
        except ImportError:
            logger.warning("AgentCore Memory constants not available")
            return None
        except Exception as e:
            logger.warning(f"Failed to store case in memory: {e}")
            return None


    def query_precedents(
        self,
        destruction_type: str,
        species: Optional[str] = None,
        top_k: int = 5,
    ) -> list[PrecedentCase]:
        """Query for relevant precedent cases from AgentCore Memory.
        
        Searches long-term memory by destruction type and optionally species.
        Falls back to static PRECEDENT_DATABASE if memory is unavailable.
        
        Args:
            destruction_type: Type of destruction to search for
            species: Optional species to filter by
            top_k: Maximum number of results to return
            
        Returns:
            List of relevant PrecedentCase objects
        """
        # Try AgentCore Memory first
        memory_results = self._query_memory_precedents(destruction_type, species, top_k)
        if memory_results:
            return memory_results

        # Fall back to static database
        logger.info("Using static precedent database for query")
        return self._query_static_precedents(destruction_type, species, top_k)

    def _query_memory_precedents(
        self,
        destruction_type: str,
        species: Optional[str],
        top_k: int,
    ) -> list[PrecedentCase]:
        """Query precedents from AgentCore Memory.
        
        Args:
            destruction_type: Type of destruction to search for
            species: Optional species to filter by
            top_k: Maximum number of results
            
        Returns:
            List of PrecedentCase objects from memory, empty if unavailable
        """
        session = self._get_or_create_session()
        if session is None:
            return []

        try:
            # Build search query
            query = f"case_record destruction_type:{destruction_type}"
            if species:
                query += f" pet_species:{species}"
            
            # Search long-term memories
            results = session.search_long_term_memories(
                query=query,
                namespace_prefix="/",
                top_k=top_k,
            )
            
            precedents = []
            for result in results:
                try:
                    # Parse the stored JSON content
                    content = result.get("content", "{}")
                    if isinstance(content, str):
                        data = json.loads(content)
                    else:
                        data = content
                    
                    # Only process case records
                    if data.get("type") != "case_record":
                        continue
                    
                    # Convert to PrecedentCase
                    precedent = PrecedentCase(
                        case_name=f"Case {data.get('case_number', 'Unknown')}",
                        year=int(data.get('timestamp', '2024')[:4]),
                        species=data.get('pet_species', 'unknown'),
                        destruction_type=data.get('destruction_type', 'unknown'),
                        verdict=data.get('verdict', 'unknown'),
                        summary=data.get('summary', ''),
                        key_argument=data.get('key_arguments', [''])[0] if data.get('key_arguments') else '',
                    )
                    precedents.append(precedent)
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    logger.debug(f"Failed to parse memory result: {e}")
                    continue
            
            if precedents:
                logger.info(f"Found {len(precedents)} precedents from AgentCore Memory")
            return precedents
            
        except Exception as e:
            logger.warning(f"Failed to query AgentCore Memory: {e}")
            return []

    def _query_static_precedents(
        self,
        destruction_type: str,
        species: Optional[str],
        top_k: int,
    ) -> list[PrecedentCase]:
        """Query precedents from static PRECEDENT_DATABASE.
        
        Args:
            destruction_type: Type of destruction to filter by
            species: Optional species to filter by
            top_k: Maximum number of results
            
        Returns:
            List of matching PrecedentCase objects
        """
        results = []
        
        for case in PRECEDENT_DATABASE:
            # Filter by destruction_type
            if case.destruction_type != destruction_type:
                continue
            
            # Filter by species if provided
            if species is not None and case.species.lower() != species.lower():
                continue
            
            results.append(case)
            
            if len(results) >= top_k:
                break
        
        return results


    def get_pet_history(
        self,
        pet_name: str,
        pet_species: Optional[str] = None,
    ) -> list[CaseMemoryRecord]:
        """Get case history for a specific pet.
        
        Queries AgentCore Memory for all previous cases involving the pet.
        Falls back to empty list if memory is unavailable (static database
        doesn't track individual pets).
        
        Args:
            pet_name: Name of the pet to search for
            pet_species: Optional species to narrow the search
            
        Returns:
            List of CaseMemoryRecord objects for the pet's history
        """
        if not pet_name:
            return []

        session = self._get_or_create_session()
        if session is None:
            logger.info("Memory unavailable, no pet history available")
            return []

        try:
            # Build search query for pet name
            query = f"case_record pet_name:{pet_name}"
            if pet_species:
                query += f" pet_species:{pet_species}"
            
            # Search long-term memories
            results = session.search_long_term_memories(
                query=query,
                namespace_prefix="/",
                top_k=20,  # Get more results for history
            )
            
            history = []
            for result in results:
                try:
                    # Parse the stored JSON content
                    content = result.get("content", "{}")
                    if isinstance(content, str):
                        data = json.loads(content)
                    else:
                        data = content
                    
                    # Only process case records
                    if data.get("type") != "case_record":
                        continue
                    
                    # Check pet name matches (case-insensitive)
                    stored_name = data.get("pet_name", "")
                    if stored_name and stored_name.lower() == pet_name.lower():
                        record = CaseMemoryRecord.from_dict(data)
                        history.append(record)
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    logger.debug(f"Failed to parse memory result: {e}")
                    continue
            
            if history:
                logger.info(f"Found {len(history)} previous cases for pet '{pet_name}'")
            return history
            
        except Exception as e:
            logger.warning(f"Failed to query pet history from AgentCore Memory: {e}")
            return []

    def is_memory_available(self) -> bool:
        """Check if AgentCore Memory is available.
        
        Returns:
            True if memory is initialized and available, False otherwise
        """
        return self._initialize_memory() and self._session_manager is not None

    def close(self) -> None:
        """Close the memory session and clean up resources."""
        self._session = None
        self._session_manager = None
        self._initialized = False

