from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CaseConnections(Base):
    __tablename__ = "case_connections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    connected_case_id = Column(Integer)
    connection_description = Column(String, nullable=True)
    is_unlocked = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CaseEndings(Base):
    __tablename__ = "case_endings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    title = Column(String)
    description = Column(String)
    ending_type = Column(String)
    required_morality_state = Column(String, nullable=True)
    requires_timeline_accuracy = Column(Integer)
    requires_full_psych_profile = Column(Integer)
    true_events_reveal = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CaseScenes(Base):
    __tablename__ = "case_scenes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    title = Column(String)
    description = Column(String)
    scene_type = Column(String)
    background_asset_key = Column(String, nullable=True)
    is_unlocked = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Cases(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    description = Column(String)
    status = Column(String)
    triggered_ending_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CrossCaseConsequenceFlags(Base):
    __tablename__ = "cross_case_consequence_flags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_state_id = Column(Integer)
    source_case_id = Column(Integer)
    target_case_id = Column(Integer)
    flag_key = Column(String)
    flag_value = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DialogueBranches(Base):
    __tablename__ = "dialogue_branches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    suspect_id = Column(Integer)
    parent_branch_id = Column(Integer, nullable=True)
    prompt_text = Column(String)
    response_text = Column(String)
    morality_tag = Column(String)
    morality_justice_delta = Column(Integer)
    morality_corruption_delta = Column(Integer)
    morality_truth_delta = Column(Integer)
    morality_deception_delta = Column(Integer)
    morality_protection_delta = Column(Integer)
    morality_exposure_delta = Column(Integer)
    stress_delta = Column(Integer)
    trust_delta = Column(Integer)
    required_evidence_id = Column(Integer, nullable=True)
    required_min_trust = Column(Integer, nullable=True)
    required_max_stress = Column(Integer, nullable=True)
    unlocks_statement_id = Column(Integer, nullable=True)
    is_locked_after_use = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    type = Column(String)
    content = Column(String)
    is_red_herring = Column(Integer)
    is_unlocked = Column(Integer)
    morality_weight = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EvidenceBoardConnections(Base):
    __tablename__ = "evidence_board_connections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_state_id = Column(Integer)
    case_id = Column(Integer)
    source_evidence_id = Column(Integer)
    target_evidence_id = Column(Integer)
    connection_label = Column(String, nullable=True)
    string_color = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EvidenceBoardLayouts(Base):
    __tablename__ = "evidence_board_layouts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_state_id = Column(Integer)
    case_id = Column(Integer)
    evidence_id = Column(Integer)
    position_x = Column(Float)
    position_y = Column(Float)
    annotation_text = Column(String, nullable=True)
    is_flagged_contradiction = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EvidenceConnections(Base):
    __tablename__ = "evidence_connections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    evidence_id = Column(Integer)
    connected_evidence_id = Column(Integer)
    connection_type = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ForensicMinigames(Base):
    __tablename__ = "forensic_minigames"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    evidence_id = Column(Integer, nullable=True)
    minigame_type = Column(String)
    difficulty_level = Column(Integer)
    puzzle_data = Column(String)
    solution_data = Column(String)
    is_optional = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerCompletedCases(Base):
    __tablename__ = "player_completed_cases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_state_id = Column(Integer)
    case_id = Column(Integer)
    triggered_ending_id = Column(Integer)
    morality_snapshot = Column(String)
    timeline_accuracy_score = Column(Integer)
    true_events_unlocked = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerDialogueHistory(Base):
    __tablename__ = "player_dialogue_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_state_id = Column(Integer)
    dialogue_branch_id = Column(Integer)
    suspect_id = Column(Integer)
    chosen_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerMinigameAttempts(Base):
    __tablename__ = "player_minigame_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_state_id = Column(Integer)
    minigame_id = Column(Integer)
    attempt_data = Column(String, nullable=True)
    is_successful = Column(Integer)
    attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerStates(Base):
    __tablename__ = "player_states"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    active_case_id = Column(Integer, nullable=True)
    morality_justice = Column(Integer)
    morality_corruption = Column(Integer)
    morality_truth = Column(Integer)
    morality_deception = Column(Integer)
    morality_protection = Column(Integer)
    morality_exposure = Column(Integer)
    total_endings_unlocked = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerTimelineReconstructions(Base):
    __tablename__ = "player_timeline_reconstructions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_state_id = Column(Integer)
    case_id = Column(Integer)
    timeline_event_id = Column(Integer)
    player_assigned_order = Column(Integer)
    is_flagged_contradiction = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerUnlockedEndings(Base):
    __tablename__ = "player_unlocked_endings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_state_id = Column(Integer)
    case_ending_id = Column(Integer)
    unlocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PsychologicalProfiles(Base):
    __tablename__ = "psychological_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    suspect_id = Column(Integer)
    profile_traits = Column(String, nullable=True)
    deception_indicators = Column(Integer)
    aggression_score = Column(Integer)
    paranoia_score = Column(Integer)
    empathy_score = Column(Integer)
    profile_completeness = Column(Integer)
    unlocked_interrogation_angles = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SceneHotspots(Base):
    __tablename__ = "scene_hotspots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scene_id = Column(Integer)
    evidence_id = Column(Integer, nullable=True)
    label = Column(String)
    position_x = Column(Float)
    position_y = Column(Float)
    interaction_type = Column(String)
    is_discovered = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SuspectStatements(Base):
    __tablename__ = "suspect_statements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    suspect_id = Column(Integer)
    case_id = Column(Integer)
    statement_text = Column(String)
    is_fabricated = Column(Integer)
    is_misremembered = Column(Integer)
    contradiction_evidence_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Suspects(Base):
    __tablename__ = "suspects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    name = Column(String)
    stress_level = Column(Integer)
    trust_level = Column(Integer)
    is_guilty = Column(Integer)
    psychological_profile = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TimelineEvents(Base):
    __tablename__ = "timeline_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    event_label = Column(String)
    event_description = Column(String)
    true_chronological_order = Column(Integer)
    source_evidence_id = Column(Integer, nullable=True)
    source_suspect_id = Column(Integer, nullable=True)
    is_contradicted = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


