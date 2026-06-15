from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CaseConnections(BaseModel):
    case_id: int
    connected_case_id: int
    connection_description: Optional[str]=None
    is_unlocked: int
    created_at_dt: Optional[Any]=None


class ReadCaseConnections(BaseModel):
    case_id: int
    connected_case_id: int
    connection_description: Optional[str]=None
    is_unlocked: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CaseEndings(BaseModel):
    case_id: int
    title: str
    description: str
    ending_type: str
    required_morality_state: Optional[str]=None
    requires_timeline_accuracy: int
    requires_full_psych_profile: int
    true_events_reveal: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCaseEndings(BaseModel):
    case_id: int
    title: str
    description: str
    ending_type: str
    required_morality_state: Optional[str]=None
    requires_timeline_accuracy: int
    requires_full_psych_profile: int
    true_events_reveal: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CaseScenes(BaseModel):
    case_id: int
    title: str
    description: str
    scene_type: str
    background_asset_key: Optional[str]=None
    is_unlocked: int
    created_at_dt: Optional[Any]=None


class ReadCaseScenes(BaseModel):
    case_id: int
    title: str
    description: str
    scene_type: str
    background_asset_key: Optional[str]=None
    is_unlocked: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Cases(BaseModel):
    title: str
    description: str
    status: str
    triggered_ending_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCases(BaseModel):
    title: str
    description: str
    status: str
    triggered_ending_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CrossCaseConsequenceFlags(BaseModel):
    player_state_id: int
    source_case_id: int
    target_case_id: int
    flag_key: str
    flag_value: str
    created_at_dt: Optional[Any]=None


class ReadCrossCaseConsequenceFlags(BaseModel):
    player_state_id: int
    source_case_id: int
    target_case_id: int
    flag_key: str
    flag_value: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DialogueBranches(BaseModel):
    suspect_id: int
    parent_branch_id: Optional[Union[int, float]]=None
    prompt_text: str
    response_text: str
    morality_tag: str
    morality_justice_delta: int
    morality_corruption_delta: int
    morality_truth_delta: int
    morality_deception_delta: int
    morality_protection_delta: int
    morality_exposure_delta: int
    stress_delta: int
    trust_delta: int
    required_evidence_id: Optional[Union[int, float]]=None
    required_min_trust: Optional[Union[int, float]]=None
    required_max_stress: Optional[Union[int, float]]=None
    unlocks_statement_id: Optional[Union[int, float]]=None
    is_locked_after_use: int
    created_at_dt: Optional[Any]=None


class ReadDialogueBranches(BaseModel):
    suspect_id: int
    parent_branch_id: Optional[Union[int, float]]=None
    prompt_text: str
    response_text: str
    morality_tag: str
    morality_justice_delta: int
    morality_corruption_delta: int
    morality_truth_delta: int
    morality_deception_delta: int
    morality_protection_delta: int
    morality_exposure_delta: int
    stress_delta: int
    trust_delta: int
    required_evidence_id: Optional[Union[int, float]]=None
    required_min_trust: Optional[Union[int, float]]=None
    required_max_stress: Optional[Union[int, float]]=None
    unlocks_statement_id: Optional[Union[int, float]]=None
    is_locked_after_use: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Evidence(BaseModel):
    case_id: int
    type: str
    content: str
    is_red_herring: int
    is_unlocked: int
    morality_weight: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEvidence(BaseModel):
    case_id: int
    type: str
    content: str
    is_red_herring: int
    is_unlocked: int
    morality_weight: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EvidenceBoardConnections(BaseModel):
    player_state_id: int
    case_id: int
    source_evidence_id: int
    target_evidence_id: int
    connection_label: Optional[str]=None
    string_color: str
    created_at_dt: Optional[Any]=None


class ReadEvidenceBoardConnections(BaseModel):
    player_state_id: int
    case_id: int
    source_evidence_id: int
    target_evidence_id: int
    connection_label: Optional[str]=None
    string_color: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EvidenceBoardLayouts(BaseModel):
    player_state_id: int
    case_id: int
    evidence_id: int
    position_x: float
    position_y: float
    annotation_text: Optional[str]=None
    is_flagged_contradiction: int
    updated_at_dt: Optional[Any]=None


class ReadEvidenceBoardLayouts(BaseModel):
    player_state_id: int
    case_id: int
    evidence_id: int
    position_x: float
    position_y: float
    annotation_text: Optional[str]=None
    is_flagged_contradiction: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EvidenceConnections(BaseModel):
    evidence_id: int
    connected_evidence_id: int
    connection_type: str
    created_at_dt: Optional[Any]=None


class ReadEvidenceConnections(BaseModel):
    evidence_id: int
    connected_evidence_id: int
    connection_type: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ForensicMinigames(BaseModel):
    case_id: int
    evidence_id: Optional[Union[int, float]]=None
    minigame_type: str
    difficulty_level: int
    puzzle_data: str
    solution_data: str
    is_optional: int
    created_at_dt: Optional[Any]=None


class ReadForensicMinigames(BaseModel):
    case_id: int
    evidence_id: Optional[Union[int, float]]=None
    minigame_type: str
    difficulty_level: int
    puzzle_data: str
    solution_data: str
    is_optional: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerCompletedCases(BaseModel):
    player_state_id: int
    case_id: int
    triggered_ending_id: int
    morality_snapshot: str
    timeline_accuracy_score: int
    true_events_unlocked: int
    completed_at_dt: Optional[Any]=None


class ReadPlayerCompletedCases(BaseModel):
    player_state_id: int
    case_id: int
    triggered_ending_id: int
    morality_snapshot: str
    timeline_accuracy_score: int
    true_events_unlocked: int
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerDialogueHistory(BaseModel):
    player_state_id: int
    dialogue_branch_id: int
    suspect_id: int
    chosen_at_dt: Optional[Any]=None


class ReadPlayerDialogueHistory(BaseModel):
    player_state_id: int
    dialogue_branch_id: int
    suspect_id: int
    chosen_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerMinigameAttempts(BaseModel):
    player_state_id: int
    minigame_id: int
    attempt_data: Optional[str]=None
    is_successful: int
    attempted_at_dt: Optional[Any]=None


class ReadPlayerMinigameAttempts(BaseModel):
    player_state_id: int
    minigame_id: int
    attempt_data: Optional[str]=None
    is_successful: int
    attempted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerStates(BaseModel):
    user_id: int
    active_case_id: Optional[Union[int, float]]=None
    morality_justice: int
    morality_corruption: int
    morality_truth: int
    morality_deception: int
    morality_protection: int
    morality_exposure: int
    total_endings_unlocked: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerStates(BaseModel):
    user_id: int
    active_case_id: Optional[Union[int, float]]=None
    morality_justice: int
    morality_corruption: int
    morality_truth: int
    morality_deception: int
    morality_protection: int
    morality_exposure: int
    total_endings_unlocked: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerTimelineReconstructions(BaseModel):
    player_state_id: int
    case_id: int
    timeline_event_id: int
    player_assigned_order: int
    is_flagged_contradiction: int
    updated_at_dt: Optional[Any]=None


class ReadPlayerTimelineReconstructions(BaseModel):
    player_state_id: int
    case_id: int
    timeline_event_id: int
    player_assigned_order: int
    is_flagged_contradiction: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerUnlockedEndings(BaseModel):
    player_state_id: int
    case_ending_id: int
    unlocked_at_dt: Optional[Any]=None


class ReadPlayerUnlockedEndings(BaseModel):
    player_state_id: int
    case_ending_id: int
    unlocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PsychologicalProfiles(BaseModel):
    suspect_id: int
    profile_traits: Optional[str]=None
    deception_indicators: int
    aggression_score: int
    paranoia_score: int
    empathy_score: int
    profile_completeness: int
    unlocked_interrogation_angles: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadPsychologicalProfiles(BaseModel):
    suspect_id: int
    profile_traits: Optional[str]=None
    deception_indicators: int
    aggression_score: int
    paranoia_score: int
    empathy_score: int
    profile_completeness: int
    unlocked_interrogation_angles: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SceneHotspots(BaseModel):
    scene_id: int
    evidence_id: Optional[Union[int, float]]=None
    label: str
    position_x: float
    position_y: float
    interaction_type: str
    is_discovered: int
    created_at_dt: Optional[Any]=None


class ReadSceneHotspots(BaseModel):
    scene_id: int
    evidence_id: Optional[Union[int, float]]=None
    label: str
    position_x: float
    position_y: float
    interaction_type: str
    is_discovered: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SuspectStatements(BaseModel):
    suspect_id: int
    case_id: int
    statement_text: str
    is_fabricated: int
    is_misremembered: int
    contradiction_evidence_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSuspectStatements(BaseModel):
    suspect_id: int
    case_id: int
    statement_text: str
    is_fabricated: int
    is_misremembered: int
    contradiction_evidence_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Suspects(BaseModel):
    case_id: int
    name: str
    stress_level: int
    trust_level: int
    is_guilty: int
    psychological_profile: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSuspects(BaseModel):
    case_id: int
    name: str
    stress_level: int
    trust_level: int
    is_guilty: int
    psychological_profile: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TimelineEvents(BaseModel):
    case_id: int
    event_label: str
    event_description: str
    true_chronological_order: int
    source_evidence_id: Optional[Union[int, float]]=None
    source_suspect_id: Optional[Union[int, float]]=None
    is_contradicted: int
    created_at_dt: Optional[Any]=None


class ReadTimelineEvents(BaseModel):
    case_id: int
    event_label: str
    event_description: str
    true_chronological_order: int
    source_evidence_id: Optional[Union[int, float]]=None
    source_suspect_id: Optional[Union[int, float]]=None
    is_contradicted: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlayerTimelineReconstructions(BaseModel):
    player_state_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    timeline_event_id: Union[int, float] = Field(...)
    player_assigned_order: Union[int, float] = Field(...)
    is_flagged_contradiction: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerTimelineReconstructionsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_state_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    timeline_event_id: Union[int, float] = Field(...)
    player_assigned_order: Union[int, float] = Field(...)
    is_flagged_contradiction: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSceneHotspots(BaseModel):
    scene_id: Union[int, float] = Field(...)
    evidence_id: Optional[Union[int, float]]=None
    label: str = Field(..., max_length=255)
    position_x: Any = Field(...)
    position_y: Any = Field(...)
    interaction_type: str = Field(..., max_length=30)
    is_discovered: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSceneHotspotsId(BaseModel):
    id: str = Field(..., max_length=100)
    scene_id: Union[int, float] = Field(...)
    evidence_id: Optional[Union[int, float]]=None
    label: str = Field(..., max_length=255)
    position_x: Any = Field(...)
    position_y: Any = Field(...)
    interaction_type: str = Field(..., max_length=30)
    is_discovered: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCaseConnections(BaseModel):
    case_id: Union[int, float] = Field(...)
    connected_case_id: Union[int, float] = Field(...)
    connection_description: Optional[str]=None
    is_unlocked: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCaseConnectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    connected_case_id: Union[int, float] = Field(...)
    connection_description: Optional[str]=None
    is_unlocked: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEvidence(BaseModel):
    case_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=30)
    content: str = Field(..., max_length=100)
    is_red_herring: Union[int, float] = Field(...)
    is_unlocked: Union[int, float] = Field(...)
    morality_weight: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEvidenceId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=30)
    content: str = Field(..., max_length=100)
    is_red_herring: Union[int, float] = Field(...)
    is_unlocked: Union[int, float] = Field(...)
    morality_weight: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPsychologicalProfiles(BaseModel):
    suspect_id: Union[int, float] = Field(...)
    profile_traits: Optional[str]=None
    deception_indicators: Union[int, float] = Field(...)
    aggression_score: Union[int, float] = Field(...)
    paranoia_score: Union[int, float] = Field(...)
    empathy_score: Union[int, float] = Field(...)
    profile_completeness: Union[int, float] = Field(...)
    unlocked_interrogation_angles: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerDialogueHistory(BaseModel):
    player_state_id: Union[int, float] = Field(...)
    dialogue_branch_id: Union[int, float] = Field(...)
    suspect_id: Union[int, float] = Field(...)
    chosen_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPsychologicalProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    suspect_id: Union[int, float] = Field(...)
    profile_traits: Optional[str]=None
    deception_indicators: Union[int, float] = Field(...)
    aggression_score: Union[int, float] = Field(...)
    paranoia_score: Union[int, float] = Field(...)
    empathy_score: Union[int, float] = Field(...)
    profile_completeness: Union[int, float] = Field(...)
    unlocked_interrogation_angles: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEvidenceBoardLayouts(BaseModel):
    player_state_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    evidence_id: Union[int, float] = Field(...)
    position_x: Any = Field(...)
    position_y: Any = Field(...)
    annotation_text: Optional[str]=None
    is_flagged_contradiction: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEvidenceBoardLayoutsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_state_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    evidence_id: Union[int, float] = Field(...)
    position_x: Any = Field(...)
    position_y: Any = Field(...)
    annotation_text: Optional[str]=None
    is_flagged_contradiction: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerDialogueHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    player_state_id: Union[int, float] = Field(...)
    dialogue_branch_id: Union[int, float] = Field(...)
    suspect_id: Union[int, float] = Field(...)
    chosen_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCaseEndings(BaseModel):
    case_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    ending_type: str = Field(..., max_length=50)
    required_morality_state: Optional[str]=None
    requires_timeline_accuracy: Union[int, float] = Field(...)
    requires_full_psych_profile: Union[int, float] = Field(...)
    true_events_reveal: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCaseEndingsId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    ending_type: str = Field(..., max_length=50)
    required_morality_state: Optional[str]=None
    requires_timeline_accuracy: Union[int, float] = Field(...)
    requires_full_psych_profile: Union[int, float] = Field(...)
    true_events_reveal: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCases(BaseModel):
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    triggered_ending_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCasesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    triggered_ending_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCaseScenes(BaseModel):
    case_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    scene_type: str = Field(..., max_length=30)
    background_asset_key: Optional[str]=None
    is_unlocked: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCaseScenesId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    scene_type: str = Field(..., max_length=30)
    background_asset_key: Optional[str]=None
    is_unlocked: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerUnlockedEndings(BaseModel):
    player_state_id: Union[int, float] = Field(...)
    case_ending_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerUnlockedEndingsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_state_id: Union[int, float] = Field(...)
    case_ending_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerStates(BaseModel):
    user_id: Union[int, float] = Field(...)
    active_case_id: Optional[Union[int, float]]=None
    morality_justice: Union[int, float] = Field(...)
    morality_corruption: Union[int, float] = Field(...)
    morality_truth: Union[int, float] = Field(...)
    morality_deception: Union[int, float] = Field(...)
    morality_protection: Union[int, float] = Field(...)
    morality_exposure: Union[int, float] = Field(...)
    total_endings_unlocked: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerStatesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    active_case_id: Optional[Union[int, float]]=None
    morality_justice: Union[int, float] = Field(...)
    morality_corruption: Union[int, float] = Field(...)
    morality_truth: Union[int, float] = Field(...)
    morality_deception: Union[int, float] = Field(...)
    morality_protection: Union[int, float] = Field(...)
    morality_exposure: Union[int, float] = Field(...)
    total_endings_unlocked: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSuspectStatements(BaseModel):
    suspect_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    statement_text: str = Field(..., max_length=100)
    is_fabricated: Union[int, float] = Field(...)
    is_misremembered: Union[int, float] = Field(...)
    contradiction_evidence_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSuspectStatementsId(BaseModel):
    id: str = Field(..., max_length=100)
    suspect_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    statement_text: str = Field(..., max_length=100)
    is_fabricated: Union[int, float] = Field(...)
    is_misremembered: Union[int, float] = Field(...)
    contradiction_evidence_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerCompletedCases(BaseModel):
    player_state_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    triggered_ending_id: Union[int, float] = Field(...)
    morality_snapshot: str = Field(..., max_length=100)
    timeline_accuracy_score: Union[int, float] = Field(...)
    true_events_unlocked: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerCompletedCasesId(BaseModel):
    id: str = Field(..., max_length=100)
    player_state_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    triggered_ending_id: Union[int, float] = Field(...)
    morality_snapshot: str = Field(..., max_length=100)
    timeline_accuracy_score: Union[int, float] = Field(...)
    true_events_unlocked: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDialogueBranches(BaseModel):
    suspect_id: Union[int, float] = Field(...)
    parent_branch_id: Optional[Union[int, float]]=None
    prompt_text: str = Field(..., max_length=100)
    response_text: str = Field(..., max_length=100)
    morality_tag: str = Field(..., max_length=30)
    morality_justice_delta: Union[int, float] = Field(...)
    morality_corruption_delta: Union[int, float] = Field(...)
    morality_truth_delta: Union[int, float] = Field(...)
    morality_deception_delta: Union[int, float] = Field(...)
    morality_protection_delta: Union[int, float] = Field(...)
    morality_exposure_delta: Union[int, float] = Field(...)
    stress_delta: Union[int, float] = Field(...)
    trust_delta: Union[int, float] = Field(...)
    required_evidence_id: Optional[Union[int, float]]=None
    required_min_trust: Optional[Union[int, float]]=None
    required_max_stress: Optional[Union[int, float]]=None
    unlocks_statement_id: Optional[Union[int, float]]=None
    is_locked_after_use: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDialogueBranchesId(BaseModel):
    id: str = Field(..., max_length=100)
    suspect_id: Union[int, float] = Field(...)
    parent_branch_id: Optional[Union[int, float]]=None
    prompt_text: str = Field(..., max_length=100)
    response_text: str = Field(..., max_length=100)
    morality_tag: str = Field(..., max_length=30)
    morality_justice_delta: Union[int, float] = Field(...)
    morality_corruption_delta: Union[int, float] = Field(...)
    morality_truth_delta: Union[int, float] = Field(...)
    morality_deception_delta: Union[int, float] = Field(...)
    morality_protection_delta: Union[int, float] = Field(...)
    morality_exposure_delta: Union[int, float] = Field(...)
    stress_delta: Union[int, float] = Field(...)
    trust_delta: Union[int, float] = Field(...)
    required_evidence_id: Optional[Union[int, float]]=None
    required_min_trust: Optional[Union[int, float]]=None
    required_max_stress: Optional[Union[int, float]]=None
    unlocks_statement_id: Optional[Union[int, float]]=None
    is_locked_after_use: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEvidenceConnections(BaseModel):
    evidence_id: Union[int, float] = Field(...)
    connected_evidence_id: Union[int, float] = Field(...)
    connection_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEvidenceConnectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    evidence_id: Union[int, float] = Field(...)
    connected_evidence_id: Union[int, float] = Field(...)
    connection_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostForensicMinigames(BaseModel):
    case_id: Union[int, float] = Field(...)
    evidence_id: Optional[Union[int, float]]=None
    minigame_type: str = Field(..., max_length=50)
    difficulty_level: Union[int, float] = Field(...)
    puzzle_data: str = Field(..., max_length=100)
    solution_data: str = Field(..., max_length=100)
    is_optional: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutForensicMinigamesId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    evidence_id: Optional[Union[int, float]]=None
    minigame_type: str = Field(..., max_length=50)
    difficulty_level: Union[int, float] = Field(...)
    puzzle_data: str = Field(..., max_length=100)
    solution_data: str = Field(..., max_length=100)
    is_optional: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEvidenceBoardConnections(BaseModel):
    player_state_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    source_evidence_id: Union[int, float] = Field(...)
    target_evidence_id: Union[int, float] = Field(...)
    connection_label: Optional[str]=None
    string_color: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerMinigameAttempts(BaseModel):
    player_state_id: Union[int, float] = Field(...)
    minigame_id: Union[int, float] = Field(...)
    attempt_data: Optional[str]=None
    is_successful: Union[int, float] = Field(...)
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerMinigameAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_state_id: Union[int, float] = Field(...)
    minigame_id: Union[int, float] = Field(...)
    attempt_data: Optional[str]=None
    is_successful: Union[int, float] = Field(...)
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCrossCaseConsequenceFlags(BaseModel):
    player_state_id: Union[int, float] = Field(...)
    source_case_id: Union[int, float] = Field(...)
    target_case_id: Union[int, float] = Field(...)
    flag_key: str = Field(..., max_length=100)
    flag_value: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCrossCaseConsequenceFlagsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_state_id: Union[int, float] = Field(...)
    source_case_id: Union[int, float] = Field(...)
    target_case_id: Union[int, float] = Field(...)
    flag_key: str = Field(..., max_length=100)
    flag_value: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEvidenceBoardConnectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_state_id: Union[int, float] = Field(...)
    case_id: Union[int, float] = Field(...)
    source_evidence_id: Union[int, float] = Field(...)
    target_evidence_id: Union[int, float] = Field(...)
    connection_label: Optional[str]=None
    string_color: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTimelineEvents(BaseModel):
    case_id: Union[int, float] = Field(...)
    event_label: str = Field(..., max_length=255)
    event_description: str = Field(..., max_length=100)
    true_chronological_order: Union[int, float] = Field(...)
    source_evidence_id: Optional[Union[int, float]]=None
    source_suspect_id: Optional[Union[int, float]]=None
    is_contradicted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTimelineEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    event_label: str = Field(..., max_length=255)
    event_description: str = Field(..., max_length=100)
    true_chronological_order: Union[int, float] = Field(...)
    source_evidence_id: Optional[Union[int, float]]=None
    source_suspect_id: Optional[Union[int, float]]=None
    is_contradicted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSuspects(BaseModel):
    case_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    stress_level: Union[int, float] = Field(...)
    trust_level: Union[int, float] = Field(...)
    is_guilty: Union[int, float] = Field(...)
    psychological_profile: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSuspectsId(BaseModel):
    id: str = Field(..., max_length=100)
    case_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    stress_level: Union[int, float] = Field(...)
    trust_level: Union[int, float] = Field(...)
    is_guilty: Union[int, float] = Field(...)
    psychological_profile: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSceneHotspotsIdQueryParams(BaseModel):
    """Query parameter validation for get_scene_hotspots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerTimelineReconstructionsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_timeline_reconstructions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerTimelineReconstructionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_timeline_reconstructions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSceneHotspotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_scene_hotspots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCaseConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_case_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCaseConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_case_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEvidenceIdQueryParams(BaseModel):
    """Query parameter validation for get_evidence_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEvidenceIdQueryParams(BaseModel):
    """Query parameter validation for delete_evidence_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPsychologicalProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_psychological_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEvidenceBoardLayoutsIdQueryParams(BaseModel):
    """Query parameter validation for get_evidence_board_layouts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePsychologicalProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_psychological_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerDialogueHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_player_dialogue_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEvidenceBoardLayoutsIdQueryParams(BaseModel):
    """Query parameter validation for delete_evidence_board_layouts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerDialogueHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_dialogue_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCasesIdQueryParams(BaseModel):
    """Query parameter validation for get_cases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCaseEndingsIdQueryParams(BaseModel):
    """Query parameter validation for get_case_endings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCaseEndingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_case_endings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCasesIdQueryParams(BaseModel):
    """Query parameter validation for delete_cases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCaseScenesIdQueryParams(BaseModel):
    """Query parameter validation for get_case_scenes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCaseScenesIdQueryParams(BaseModel):
    """Query parameter validation for delete_case_scenes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerUnlockedEndingsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_unlocked_endings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerUnlockedEndingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_unlocked_endings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerStatesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_states_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerStatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_states_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSuspectStatementsIdQueryParams(BaseModel):
    """Query parameter validation for get_suspect_statements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSuspectStatementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_suspect_statements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerCompletedCasesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_completed_cases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerCompletedCasesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_completed_cases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDialogueBranchesIdQueryParams(BaseModel):
    """Query parameter validation for get_dialogue_branches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDialogueBranchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_dialogue_branches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEvidenceConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_evidence_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEvidenceConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_evidence_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetForensicMinigamesIdQueryParams(BaseModel):
    """Query parameter validation for get_forensic_minigames_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteForensicMinigamesIdQueryParams(BaseModel):
    """Query parameter validation for delete_forensic_minigames_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEvidenceBoardConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_evidence_board_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerMinigameAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_minigame_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerMinigameAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_minigame_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCrossCaseConsequenceFlagsIdQueryParams(BaseModel):
    """Query parameter validation for get_cross_case_consequence_flags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCrossCaseConsequenceFlagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cross_case_consequence_flags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEvidenceBoardConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_evidence_board_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTimelineEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_timeline_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTimelineEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_timeline_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSuspectsIdQueryParams(BaseModel):
    """Query parameter validation for get_suspects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSuspectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_suspects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
