# Implementation Plan

- [x] 1. Set up project structure and core data models
  - [x] 1.1 Create directory structure for PawLegal agent
    - Create `agents/paw_legal/` directory with `__init__.py`
    - Create `agents/paw_legal/models.py` for data classes
    - Create `agents/paw_legal/tools/` directory for tool implementations
    - Create `agents/paw_legal/prompts/` directory for system prompts
    - Create `requirements.txt` with dependencies (strands-agents, reportlab, hypothesis)
    - _Requirements: 7.1_

  - [x] 1.2 Implement core data models and enums
    - Implement `DestructionType`, `VerdictType`, `BlameTarget` enums
    - Implement `EvidenceReport`, `ProsecutionBrief`, `DefenseBrief`, `BlameRedirection` dataclasses
    - Implement `PrecedentCase`, `Verdict`, `CaseResult` dataclasses
    - Add validation methods for required fields
    - _Requirements: 1.3, 2.3, 3.3, 4.3, 5.2_

  - [ ]* 1.3 Write property tests for data model validation
    - **Property 3: Evidence Report Schema Completeness**
    - **Property 4: Prosecution Brief Completeness**
    - **Property 7: Defense Brief Schema Completeness**
    - **Property 9: Precedent Case Schema Completeness**
    - **Property 11: Verdict Schema Completeness**
    - **Validates: Requirements 1.3, 2.3, 3.3, 4.3, 5.2**

    - [x] 2. Implement Precedent Database
  - [x] 2.1 Create precedent database with famous pet cases
    - Create `agents/paw_legal/precedents.py`
    - Populate with 10+ famous pet destruction cases (creative/humorous)
    - Implement `query_precedents` tool function with filtering by destruction_type and species
    - _Requirements: 4.1, 4.2, 4.3_

  - [ ]* 2.2 Write property tests for precedent database
    - **Property 8: Precedent Query Filtering**
    - **Validates: Requirements 4.2**

- [x] 3. Implement Evidence Analyzer Tool
  - [x] 3.1 Create evidence analyzer tool
    - Create `agents/paw_legal/tools/evidence_analyzer.py`
    - Implement image validation (format, size checks)
    - Implement `analyze_evidence` tool using Nova Pro vision model
    - Return structured `EvidenceReport`
    - _Requirements: 1.1, 1.2, 1.3, 1.4_

  - [ ]* 3.2 Write property tests for evidence analyzer
    - **Property 1: Valid Image Acceptance**
    - **Property 2: Invalid File Rejection**
    - **Validates: Requirements 1.1, 1.4**

- [x] 4. Implement Prosecutor Agent Tool
  - [x] 4.1 Create prosecutor system prompt
    - Create `agents/paw_legal/prompts/prosecutor.py`
    - Define dramatic prosecutor persona
    - Include instructions for opportunity/motive/means arguments
    - _Requirements: 2.1, 2.2_

  - [x] 4.2 Implement prosecutor agent tool
    - Create `agents/paw_legal/tools/prosecutor.py`
    - Implement `prosecutor_agent` tool function
    - Use Nova Lite model for cost efficiency
    - Return structured `ProsecutionBrief`
    - _Requirements: 2.1, 2.2, 2.3_

  - [ ]* 4.3 Write property tests for prosecutor agent
    - **Property 4: Prosecution Brief Completeness** (integration test)
    - **Validates: Requirements 2.1, 2.2, 2.3**

- [x] 5. Implement Defense Attorney Agent Tool
  - [x] 5.1 Create defense attorney system prompt
    - Create `agents/paw_legal/prompts/defense.py`
    - Define passionate defense attorney persona
    - Include blame redirection strategies and precedent citation instructions
    - _Requirements: 3.1, 3.2, 8.1, 8.2_

  - [x] 5.2 Implement defense attorney agent tool
    - Create `agents/paw_legal/tools/defense.py`
    - Implement `defense_attorney_agent` tool function
    - Integrate `query_precedents` tool for case citations
    - Use Nova Pro model for complex reasoning
    - Return structured `DefenseBrief`
    - _Requirements: 3.1, 3.2, 3.3, 3.4_

  - [ ]* 5.3 Write property tests for defense attorney agent
    - **Property 5: Defense Counter-Argument Coverage**
    - **Property 6: Defense Blame Redirection Presence**
    - **Validates: Requirements 3.1, 3.2**

- [x] 6. Implement Judge Agent Tool
  - [x] 6.1 Create judge system prompt
    - Create `agents/paw_legal/prompts/judge.py`
    - Define wise, dramatic judge persona
    - Include verdict criteria and tone guidelines
    - _Requirements: 5.1, 5.3, 5.4_

  - [x] 6.2 Implement judge agent tool
    - Create `agents/paw_legal/tools/judge.py`
    - Implement `judge_agent` tool function
    - Evaluate both briefs and render verdict
    - Use Nova Pro model
    - Return structured `Verdict`
    - _Requirements: 5.1, 5.2, 5.3, 5.4_

  - [ ]* 6.3 Write property tests for judge agent
    - **Property 10: Verdict References Both Sides**
    - **Property 12: Verdict Tone Matches Ruling**
    - **Validates: Requirements 5.1, 5.3, 5.4**

- [x] 7. Checkpoint - Ensure all agent tools work independently
  - Ensure all tests pass, ask the user if questions arise.

- [x] 8. Implement Certificate Generator Tool
  - [x] 8.1 Implement certificate PDF generator
    - Create `agents/paw_legal/tools/certificate.py`
    - Use ReportLab to create official-looking certificate
    - Include pet name, case number, date, verdict, signature line
    - Add decorative borders and legal-style formatting
    - Implement unique case number generation
    - _Requirements: 6.1, 6.2, 6.3, 6.4_

  - [ ]* 8.2 Write property tests for certificate generator
    - **Property 13: Certificate Generation for Favorable Verdicts**
    - **Property 14: Certificate Content Completeness**
    - **Property 15: Case Number Uniqueness**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4**

- [x] 9. Implement Orchestrator Agent
  - [x] 9.1 Create orchestrator system prompt
    - Create `agents/paw_legal/prompts/orchestrator.py`
    - Define courtroom coordinator persona
    - Include phase sequencing instructions
    - _Requirements: 7.1, 7.2_

  - [x] 9.2 Implement orchestrator agent
    - Create `agents/paw_legal/agent.py`
    - Implement `PawLegalOrchestrator` class
    - Wire all tool agents together
    - Implement `process_case` method for end-to-end flow
    - Generate case transcript with section headers
    - _Requirements: 7.1, 7.2, 7.3, 7.4_

  - [ ]* 9.3 Write property tests for orchestration
    - **Property 16: Case Orchestration Sequence**
    - **Property 17: Context Propagation**
    - **Property 18: Transcript Completeness**
    - **Validates: Requirements 7.1, 7.2, 7.3**

- [x] 10. Checkpoint - Ensure end-to-end flow works
  - Ensure all tests pass, ask the user if questions arise.

- [x] 11. Create AgentCore deployment configuration
  - [x] 11.1 Create AgentCore entrypoint
    - Create `agents/paw_legal/main.py` with BedrockAgentCoreApp
    - Implement `invoke` entrypoint accepting image and pet info
    - Return case result with transcript and certificate
    - _Requirements: 7.1_

  - [x] 11.2 Configure for AgentCore deployment
    - Run `agentcore configure` to generate `.bedrock_agentcore.yaml`
    - Verify configuration includes all dependencies
    - _Requirements: 7.1_

- [x] 12. Final Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.
