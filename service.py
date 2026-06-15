from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_case_scenes(
    request: Request,
    db: Session,
):

    query = db.query(models.CaseScenes)

    case_scenes_all = query.all()
    case_scenes_all = (
        [new_data.to_dict() for new_data in case_scenes_all]
        if case_scenes_all
        else case_scenes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_scenes_all": case_scenes_all},
    }
    return res


async def get_player_timeline_reconstructions(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerTimelineReconstructions)

    player_timeline_reconstructions_all = query.all()
    player_timeline_reconstructions_all = (
        [new_data.to_dict() for new_data in player_timeline_reconstructions_all]
        if player_timeline_reconstructions_all
        else player_timeline_reconstructions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_timeline_reconstructions_all": player_timeline_reconstructions_all
        },
    }
    return res


async def get_scene_hotspots(
    request: Request,
    db: Session,
):

    query = db.query(models.SceneHotspots)

    scene_hotspots_all = query.all()
    scene_hotspots_all = (
        [new_data.to_dict() for new_data in scene_hotspots_all]
        if scene_hotspots_all
        else scene_hotspots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_hotspots_all": scene_hotspots_all},
    }
    return res


async def get_scene_hotspots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SceneHotspots)
    query = query.filter(and_(models.SceneHotspots.id == id))

    scene_hotspots_one = query.first()

    scene_hotspots_one = (
        (
            scene_hotspots_one.to_dict()
            if hasattr(scene_hotspots_one, "to_dict")
            else vars(scene_hotspots_one)
        )
        if scene_hotspots_one
        else scene_hotspots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_hotspots_one": scene_hotspots_one},
    }
    return res


async def get_player_timeline_reconstructions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerTimelineReconstructions)
    query = query.filter(and_(models.PlayerTimelineReconstructions.id == id))

    player_timeline_reconstructions_one = query.first()

    player_timeline_reconstructions_one = (
        (
            player_timeline_reconstructions_one.to_dict()
            if hasattr(player_timeline_reconstructions_one, "to_dict")
            else vars(player_timeline_reconstructions_one)
        )
        if player_timeline_reconstructions_one
        else player_timeline_reconstructions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_timeline_reconstructions_one": player_timeline_reconstructions_one
        },
    }
    return res


async def post_player_timeline_reconstructions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerTimelineReconstructions,
):
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_id: Union[int, float] = raw_data.case_id
    timeline_event_id: Union[int, float] = raw_data.timeline_event_id
    player_assigned_order: Union[int, float] = raw_data.player_assigned_order
    is_flagged_contradiction: Union[int, float] = raw_data.is_flagged_contradiction
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "updated_at_dt": updated_at_dt,
        "player_state_id": player_state_id,
        "timeline_event_id": timeline_event_id,
        "player_assigned_order": player_assigned_order,
        "is_flagged_contradiction": is_flagged_contradiction,
    }
    new_player_timeline_reconstructions = models.PlayerTimelineReconstructions(
        **record_to_be_added
    )
    db.add(new_player_timeline_reconstructions)
    db.commit()
    db.refresh(new_player_timeline_reconstructions)
    player_timeline_reconstructions_inserted_record = (
        new_player_timeline_reconstructions.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_timeline_reconstructions_inserted_record": player_timeline_reconstructions_inserted_record
        },
    }
    return res


async def put_player_timeline_reconstructions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerTimelineReconstructionsId,
):
    id: str = raw_data.id
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_id: Union[int, float] = raw_data.case_id
    timeline_event_id: Union[int, float] = raw_data.timeline_event_id
    player_assigned_order: Union[int, float] = raw_data.player_assigned_order
    is_flagged_contradiction: Union[int, float] = raw_data.is_flagged_contradiction
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerTimelineReconstructions)
    query = query.filter(and_(models.PlayerTimelineReconstructions.id == id))
    player_timeline_reconstructions_edited_record = query.first()

    if player_timeline_reconstructions_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "updated_at_dt": updated_at_dt,
            "player_state_id": player_state_id,
            "timeline_event_id": timeline_event_id,
            "player_assigned_order": player_assigned_order,
            "is_flagged_contradiction": is_flagged_contradiction,
        }.items():
            setattr(player_timeline_reconstructions_edited_record, key, value)

        db.commit()

        db.refresh(player_timeline_reconstructions_edited_record)

        player_timeline_reconstructions_edited_record = (
            player_timeline_reconstructions_edited_record.to_dict()
            if hasattr(player_timeline_reconstructions_edited_record, "to_dict")
            else vars(player_timeline_reconstructions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_timeline_reconstructions_edited_record": player_timeline_reconstructions_edited_record
        },
    }
    return res


async def delete_player_timeline_reconstructions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerTimelineReconstructions)
    query = query.filter(and_(models.PlayerTimelineReconstructions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_timeline_reconstructions_deleted = record_to_delete.to_dict()
    else:
        player_timeline_reconstructions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_timeline_reconstructions_deleted": player_timeline_reconstructions_deleted
        },
    }
    return res


async def post_scene_hotspots(
    request: Request,
    db: Session,
    raw_data: schemas.PostSceneHotspots,
):
    scene_id: Union[int, float] = raw_data.scene_id
    evidence_id: Union[int, float] = raw_data.evidence_id
    label: str = raw_data.label
    position_x: float = raw_data.position_x
    position_y: float = raw_data.position_y
    interaction_type: str = raw_data.interaction_type
    is_discovered: Union[int, float] = raw_data.is_discovered
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "scene_id": scene_id,
        "position_x": position_x,
        "position_y": position_y,
        "evidence_id": evidence_id,
        "created_at_dt": created_at_dt,
        "is_discovered": is_discovered,
        "interaction_type": interaction_type,
    }
    new_scene_hotspots = models.SceneHotspots(**record_to_be_added)
    db.add(new_scene_hotspots)
    db.commit()
    db.refresh(new_scene_hotspots)
    scene_hotspots_inserted_record = new_scene_hotspots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_hotspots_inserted_record": scene_hotspots_inserted_record},
    }
    return res


async def put_scene_hotspots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSceneHotspotsId,
):
    id: str = raw_data.id
    scene_id: Union[int, float] = raw_data.scene_id
    evidence_id: Union[int, float] = raw_data.evidence_id
    label: str = raw_data.label
    position_x: float = raw_data.position_x
    position_y: float = raw_data.position_y
    interaction_type: str = raw_data.interaction_type
    is_discovered: Union[int, float] = raw_data.is_discovered
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SceneHotspots)
    query = query.filter(and_(models.SceneHotspots.id == id))
    scene_hotspots_edited_record = query.first()

    if scene_hotspots_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "scene_id": scene_id,
            "position_x": position_x,
            "position_y": position_y,
            "evidence_id": evidence_id,
            "created_at_dt": created_at_dt,
            "is_discovered": is_discovered,
            "interaction_type": interaction_type,
        }.items():
            setattr(scene_hotspots_edited_record, key, value)

        db.commit()

        db.refresh(scene_hotspots_edited_record)

        scene_hotspots_edited_record = (
            scene_hotspots_edited_record.to_dict()
            if hasattr(scene_hotspots_edited_record, "to_dict")
            else vars(scene_hotspots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_hotspots_edited_record": scene_hotspots_edited_record},
    }
    return res


async def get_case_connections(
    request: Request,
    db: Session,
):

    query = db.query(models.CaseConnections)

    case_connections_all = query.all()
    case_connections_all = (
        [new_data.to_dict() for new_data in case_connections_all]
        if case_connections_all
        else case_connections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_connections_all": case_connections_all},
    }
    return res


async def get_evidence(
    request: Request,
    db: Session,
):

    query = db.query(models.Evidence)

    evidence_all = query.all()
    evidence_all = (
        [new_data.to_dict() for new_data in evidence_all]
        if evidence_all
        else evidence_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_all": evidence_all},
    }
    return res


async def delete_scene_hotspots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SceneHotspots)
    query = query.filter(and_(models.SceneHotspots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scene_hotspots_deleted = record_to_delete.to_dict()
    else:
        scene_hotspots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scene_hotspots_deleted": scene_hotspots_deleted},
    }
    return res


async def get_case_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CaseConnections)
    query = query.filter(and_(models.CaseConnections.id == id))

    case_connections_one = query.first()

    case_connections_one = (
        (
            case_connections_one.to_dict()
            if hasattr(case_connections_one, "to_dict")
            else vars(case_connections_one)
        )
        if case_connections_one
        else case_connections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_connections_one": case_connections_one},
    }
    return res


async def post_case_connections(
    request: Request,
    db: Session,
    raw_data: schemas.PostCaseConnections,
):
    case_id: Union[int, float] = raw_data.case_id
    connected_case_id: Union[int, float] = raw_data.connected_case_id
    connection_description: str = raw_data.connection_description
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "is_unlocked": is_unlocked,
        "created_at_dt": created_at_dt,
        "connected_case_id": connected_case_id,
        "connection_description": connection_description,
    }
    new_case_connections = models.CaseConnections(**record_to_be_added)
    db.add(new_case_connections)
    db.commit()
    db.refresh(new_case_connections)
    case_connections_inserted_record = new_case_connections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_connections_inserted_record": case_connections_inserted_record},
    }
    return res


async def put_case_connections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCaseConnectionsId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    connected_case_id: Union[int, float] = raw_data.connected_case_id
    connection_description: str = raw_data.connection_description
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CaseConnections)
    query = query.filter(and_(models.CaseConnections.id == id))
    case_connections_edited_record = query.first()

    if case_connections_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "is_unlocked": is_unlocked,
            "created_at_dt": created_at_dt,
            "connected_case_id": connected_case_id,
            "connection_description": connection_description,
        }.items():
            setattr(case_connections_edited_record, key, value)

        db.commit()

        db.refresh(case_connections_edited_record)

        case_connections_edited_record = (
            case_connections_edited_record.to_dict()
            if hasattr(case_connections_edited_record, "to_dict")
            else vars(case_connections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_connections_edited_record": case_connections_edited_record},
    }
    return res


async def delete_case_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CaseConnections)
    query = query.filter(and_(models.CaseConnections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        case_connections_deleted = record_to_delete.to_dict()
    else:
        case_connections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_connections_deleted": case_connections_deleted},
    }
    return res


async def get_evidence_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Evidence)
    query = query.filter(and_(models.Evidence.id == id))

    evidence_one = query.first()

    evidence_one = (
        (
            evidence_one.to_dict()
            if hasattr(evidence_one, "to_dict")
            else vars(evidence_one)
        )
        if evidence_one
        else evidence_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_one": evidence_one},
    }
    return res


async def post_evidence(
    request: Request,
    db: Session,
    raw_data: schemas.PostEvidence,
):
    case_id: Union[int, float] = raw_data.case_id
    type: str = raw_data.type
    content: str = raw_data.content
    is_red_herring: Union[int, float] = raw_data.is_red_herring
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    morality_weight: Union[int, float] = raw_data.morality_weight
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "type": type,
        "case_id": case_id,
        "content": content,
        "is_unlocked": is_unlocked,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "is_red_herring": is_red_herring,
        "morality_weight": morality_weight,
    }
    new_evidence = models.Evidence(**record_to_be_added)
    db.add(new_evidence)
    db.commit()
    db.refresh(new_evidence)
    evidence_inserted_record = new_evidence.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_inserted_record": evidence_inserted_record},
    }
    return res


async def put_evidence_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEvidenceId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    type: str = raw_data.type
    content: str = raw_data.content
    is_red_herring: Union[int, float] = raw_data.is_red_herring
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    morality_weight: Union[int, float] = raw_data.morality_weight
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Evidence)
    query = query.filter(and_(models.Evidence.id == id))
    evidence_edited_record = query.first()

    if evidence_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "case_id": case_id,
            "content": content,
            "is_unlocked": is_unlocked,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "is_red_herring": is_red_herring,
            "morality_weight": morality_weight,
        }.items():
            setattr(evidence_edited_record, key, value)

        db.commit()

        db.refresh(evidence_edited_record)

        evidence_edited_record = (
            evidence_edited_record.to_dict()
            if hasattr(evidence_edited_record, "to_dict")
            else vars(evidence_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_edited_record": evidence_edited_record},
    }
    return res


async def delete_evidence_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Evidence)
    query = query.filter(and_(models.Evidence.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        evidence_deleted = record_to_delete.to_dict()
    else:
        evidence_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_deleted": evidence_deleted},
    }
    return res


async def get_psychological_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.PsychologicalProfiles)

    psychological_profiles_all = query.all()
    psychological_profiles_all = (
        [new_data.to_dict() for new_data in psychological_profiles_all]
        if psychological_profiles_all
        else psychological_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"psychological_profiles_all": psychological_profiles_all},
    }
    return res


async def get_psychological_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PsychologicalProfiles)
    query = query.filter(and_(models.PsychologicalProfiles.id == id))

    psychological_profiles_one = query.first()

    psychological_profiles_one = (
        (
            psychological_profiles_one.to_dict()
            if hasattr(psychological_profiles_one, "to_dict")
            else vars(psychological_profiles_one)
        )
        if psychological_profiles_one
        else psychological_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"psychological_profiles_one": psychological_profiles_one},
    }
    return res


async def get_evidence_board_layouts(
    request: Request,
    db: Session,
):

    query = db.query(models.EvidenceBoardLayouts)

    evidence_board_layouts_all = query.all()
    evidence_board_layouts_all = (
        [new_data.to_dict() for new_data in evidence_board_layouts_all]
        if evidence_board_layouts_all
        else evidence_board_layouts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_board_layouts_all": evidence_board_layouts_all},
    }
    return res


async def post_psychological_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostPsychologicalProfiles,
):
    suspect_id: Union[int, float] = raw_data.suspect_id
    profile_traits: str = raw_data.profile_traits
    deception_indicators: Union[int, float] = raw_data.deception_indicators
    aggression_score: Union[int, float] = raw_data.aggression_score
    paranoia_score: Union[int, float] = raw_data.paranoia_score
    empathy_score: Union[int, float] = raw_data.empathy_score
    profile_completeness: Union[int, float] = raw_data.profile_completeness
    unlocked_interrogation_angles: str = raw_data.unlocked_interrogation_angles
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "suspect_id": suspect_id,
        "empathy_score": empathy_score,
        "updated_at_dt": updated_at_dt,
        "paranoia_score": paranoia_score,
        "profile_traits": profile_traits,
        "aggression_score": aggression_score,
        "deception_indicators": deception_indicators,
        "profile_completeness": profile_completeness,
        "unlocked_interrogation_angles": unlocked_interrogation_angles,
    }
    new_psychological_profiles = models.PsychologicalProfiles(**record_to_be_added)
    db.add(new_psychological_profiles)
    db.commit()
    db.refresh(new_psychological_profiles)
    psychological_profiles_inserted_record = new_psychological_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "psychological_profiles_inserted_record": psychological_profiles_inserted_record
        },
    }
    return res


async def get_evidence_board_layouts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EvidenceBoardLayouts)
    query = query.filter(and_(models.EvidenceBoardLayouts.id == id))

    evidence_board_layouts_one = query.first()

    evidence_board_layouts_one = (
        (
            evidence_board_layouts_one.to_dict()
            if hasattr(evidence_board_layouts_one, "to_dict")
            else vars(evidence_board_layouts_one)
        )
        if evidence_board_layouts_one
        else evidence_board_layouts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_board_layouts_one": evidence_board_layouts_one},
    }
    return res


async def post_player_dialogue_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerDialogueHistory,
):
    player_state_id: Union[int, float] = raw_data.player_state_id
    dialogue_branch_id: Union[int, float] = raw_data.dialogue_branch_id
    suspect_id: Union[int, float] = raw_data.suspect_id
    chosen_at_dt: str = convert_to_datetime(raw_data.chosen_at_dt)

    record_to_be_added = {
        "suspect_id": suspect_id,
        "chosen_at_dt": chosen_at_dt,
        "player_state_id": player_state_id,
        "dialogue_branch_id": dialogue_branch_id,
    }
    new_player_dialogue_history = models.PlayerDialogueHistory(**record_to_be_added)
    db.add(new_player_dialogue_history)
    db.commit()
    db.refresh(new_player_dialogue_history)
    player_dialogue_history_inserted_record = new_player_dialogue_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_dialogue_history_inserted_record": player_dialogue_history_inserted_record
        },
    }
    return res


async def put_psychological_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPsychologicalProfilesId,
):
    id: str = raw_data.id
    suspect_id: Union[int, float] = raw_data.suspect_id
    profile_traits: str = raw_data.profile_traits
    deception_indicators: Union[int, float] = raw_data.deception_indicators
    aggression_score: Union[int, float] = raw_data.aggression_score
    paranoia_score: Union[int, float] = raw_data.paranoia_score
    empathy_score: Union[int, float] = raw_data.empathy_score
    profile_completeness: Union[int, float] = raw_data.profile_completeness
    unlocked_interrogation_angles: str = raw_data.unlocked_interrogation_angles
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PsychologicalProfiles)
    query = query.filter(and_(models.PsychologicalProfiles.id == id))
    psychological_profiles_edited_record = query.first()

    if psychological_profiles_edited_record:
        for key, value in {
            "id": id,
            "suspect_id": suspect_id,
            "empathy_score": empathy_score,
            "updated_at_dt": updated_at_dt,
            "paranoia_score": paranoia_score,
            "profile_traits": profile_traits,
            "aggression_score": aggression_score,
            "deception_indicators": deception_indicators,
            "profile_completeness": profile_completeness,
            "unlocked_interrogation_angles": unlocked_interrogation_angles,
        }.items():
            setattr(psychological_profiles_edited_record, key, value)

        db.commit()

        db.refresh(psychological_profiles_edited_record)

        psychological_profiles_edited_record = (
            psychological_profiles_edited_record.to_dict()
            if hasattr(psychological_profiles_edited_record, "to_dict")
            else vars(psychological_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "psychological_profiles_edited_record": psychological_profiles_edited_record
        },
    }
    return res


async def get_player_dialogue_history(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerDialogueHistory)

    player_dialogue_history_all = query.all()
    player_dialogue_history_all = (
        [new_data.to_dict() for new_data in player_dialogue_history_all]
        if player_dialogue_history_all
        else player_dialogue_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_dialogue_history_all": player_dialogue_history_all},
    }
    return res


async def delete_psychological_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PsychologicalProfiles)
    query = query.filter(and_(models.PsychologicalProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        psychological_profiles_deleted = record_to_delete.to_dict()
    else:
        psychological_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"psychological_profiles_deleted": psychological_profiles_deleted},
    }
    return res


async def get_player_dialogue_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerDialogueHistory)
    query = query.filter(and_(models.PlayerDialogueHistory.id == id))

    player_dialogue_history_one = query.first()

    player_dialogue_history_one = (
        (
            player_dialogue_history_one.to_dict()
            if hasattr(player_dialogue_history_one, "to_dict")
            else vars(player_dialogue_history_one)
        )
        if player_dialogue_history_one
        else player_dialogue_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_dialogue_history_one": player_dialogue_history_one},
    }
    return res


async def post_evidence_board_layouts(
    request: Request,
    db: Session,
    raw_data: schemas.PostEvidenceBoardLayouts,
):
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_id: Union[int, float] = raw_data.case_id
    evidence_id: Union[int, float] = raw_data.evidence_id
    position_x: float = raw_data.position_x
    position_y: float = raw_data.position_y
    annotation_text: str = raw_data.annotation_text
    is_flagged_contradiction: Union[int, float] = raw_data.is_flagged_contradiction
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "position_x": position_x,
        "position_y": position_y,
        "evidence_id": evidence_id,
        "updated_at_dt": updated_at_dt,
        "annotation_text": annotation_text,
        "player_state_id": player_state_id,
        "is_flagged_contradiction": is_flagged_contradiction,
    }
    new_evidence_board_layouts = models.EvidenceBoardLayouts(**record_to_be_added)
    db.add(new_evidence_board_layouts)
    db.commit()
    db.refresh(new_evidence_board_layouts)
    evidence_board_layouts_inserted_record = new_evidence_board_layouts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "evidence_board_layouts_inserted_record": evidence_board_layouts_inserted_record
        },
    }
    return res


async def put_evidence_board_layouts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEvidenceBoardLayoutsId,
):
    id: str = raw_data.id
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_id: Union[int, float] = raw_data.case_id
    evidence_id: Union[int, float] = raw_data.evidence_id
    position_x: float = raw_data.position_x
    position_y: float = raw_data.position_y
    annotation_text: str = raw_data.annotation_text
    is_flagged_contradiction: Union[int, float] = raw_data.is_flagged_contradiction
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EvidenceBoardLayouts)
    query = query.filter(and_(models.EvidenceBoardLayouts.id == id))
    evidence_board_layouts_edited_record = query.first()

    if evidence_board_layouts_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "position_x": position_x,
            "position_y": position_y,
            "evidence_id": evidence_id,
            "updated_at_dt": updated_at_dt,
            "annotation_text": annotation_text,
            "player_state_id": player_state_id,
            "is_flagged_contradiction": is_flagged_contradiction,
        }.items():
            setattr(evidence_board_layouts_edited_record, key, value)

        db.commit()

        db.refresh(evidence_board_layouts_edited_record)

        evidence_board_layouts_edited_record = (
            evidence_board_layouts_edited_record.to_dict()
            if hasattr(evidence_board_layouts_edited_record, "to_dict")
            else vars(evidence_board_layouts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "evidence_board_layouts_edited_record": evidence_board_layouts_edited_record
        },
    }
    return res


async def delete_evidence_board_layouts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EvidenceBoardLayouts)
    query = query.filter(and_(models.EvidenceBoardLayouts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        evidence_board_layouts_deleted = record_to_delete.to_dict()
    else:
        evidence_board_layouts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_board_layouts_deleted": evidence_board_layouts_deleted},
    }
    return res


async def put_player_dialogue_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerDialogueHistoryId,
):
    id: str = raw_data.id
    player_state_id: Union[int, float] = raw_data.player_state_id
    dialogue_branch_id: Union[int, float] = raw_data.dialogue_branch_id
    suspect_id: Union[int, float] = raw_data.suspect_id
    chosen_at_dt: str = convert_to_datetime(raw_data.chosen_at_dt)

    query = db.query(models.PlayerDialogueHistory)
    query = query.filter(and_(models.PlayerDialogueHistory.id == id))
    player_dialogue_history_edited_record = query.first()

    if player_dialogue_history_edited_record:
        for key, value in {
            "id": id,
            "suspect_id": suspect_id,
            "chosen_at_dt": chosen_at_dt,
            "player_state_id": player_state_id,
            "dialogue_branch_id": dialogue_branch_id,
        }.items():
            setattr(player_dialogue_history_edited_record, key, value)

        db.commit()

        db.refresh(player_dialogue_history_edited_record)

        player_dialogue_history_edited_record = (
            player_dialogue_history_edited_record.to_dict()
            if hasattr(player_dialogue_history_edited_record, "to_dict")
            else vars(player_dialogue_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_dialogue_history_edited_record": player_dialogue_history_edited_record
        },
    }
    return res


async def delete_player_dialogue_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerDialogueHistory)
    query = query.filter(and_(models.PlayerDialogueHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_dialogue_history_deleted = record_to_delete.to_dict()
    else:
        player_dialogue_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_dialogue_history_deleted": player_dialogue_history_deleted},
    }
    return res


async def get_cases(
    request: Request,
    db: Session,
):

    query = db.query(models.Cases)

    cases_all = query.all()
    cases_all = (
        [new_data.to_dict() for new_data in cases_all] if cases_all else cases_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cases_all": cases_all},
    }
    return res


async def get_case_endings(
    request: Request,
    db: Session,
):

    query = db.query(models.CaseEndings)

    case_endings_all = query.all()
    case_endings_all = (
        [new_data.to_dict() for new_data in case_endings_all]
        if case_endings_all
        else case_endings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_endings_all": case_endings_all},
    }
    return res


async def get_cases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Cases)
    query = query.filter(and_(models.Cases.id == id))

    cases_one = query.first()

    cases_one = (
        (cases_one.to_dict() if hasattr(cases_one, "to_dict") else vars(cases_one))
        if cases_one
        else cases_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cases_one": cases_one},
    }
    return res


async def get_case_endings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CaseEndings)
    query = query.filter(and_(models.CaseEndings.id == id))

    case_endings_one = query.first()

    case_endings_one = (
        (
            case_endings_one.to_dict()
            if hasattr(case_endings_one, "to_dict")
            else vars(case_endings_one)
        )
        if case_endings_one
        else case_endings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_endings_one": case_endings_one},
    }
    return res


async def post_case_endings(
    request: Request,
    db: Session,
    raw_data: schemas.PostCaseEndings,
):
    case_id: Union[int, float] = raw_data.case_id
    title: str = raw_data.title
    description: str = raw_data.description
    ending_type: str = raw_data.ending_type
    required_morality_state: str = raw_data.required_morality_state
    requires_timeline_accuracy: Union[int, float] = raw_data.requires_timeline_accuracy
    requires_full_psych_profile: Union[int, float] = (
        raw_data.requires_full_psych_profile
    )
    true_events_reveal: str = raw_data.true_events_reveal
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "case_id": case_id,
        "description": description,
        "ending_type": ending_type,
        "created_at_dt": created_at_dt,
        "true_events_reveal": true_events_reveal,
        "required_morality_state": required_morality_state,
        "requires_timeline_accuracy": requires_timeline_accuracy,
        "requires_full_psych_profile": requires_full_psych_profile,
    }
    new_case_endings = models.CaseEndings(**record_to_be_added)
    db.add(new_case_endings)
    db.commit()
    db.refresh(new_case_endings)
    case_endings_inserted_record = new_case_endings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_endings_inserted_record": case_endings_inserted_record},
    }
    return res


async def put_case_endings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCaseEndingsId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    title: str = raw_data.title
    description: str = raw_data.description
    ending_type: str = raw_data.ending_type
    required_morality_state: str = raw_data.required_morality_state
    requires_timeline_accuracy: Union[int, float] = raw_data.requires_timeline_accuracy
    requires_full_psych_profile: Union[int, float] = (
        raw_data.requires_full_psych_profile
    )
    true_events_reveal: str = raw_data.true_events_reveal
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CaseEndings)
    query = query.filter(and_(models.CaseEndings.id == id))
    case_endings_edited_record = query.first()

    if case_endings_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "case_id": case_id,
            "description": description,
            "ending_type": ending_type,
            "created_at_dt": created_at_dt,
            "true_events_reveal": true_events_reveal,
            "required_morality_state": required_morality_state,
            "requires_timeline_accuracy": requires_timeline_accuracy,
            "requires_full_psych_profile": requires_full_psych_profile,
        }.items():
            setattr(case_endings_edited_record, key, value)

        db.commit()

        db.refresh(case_endings_edited_record)

        case_endings_edited_record = (
            case_endings_edited_record.to_dict()
            if hasattr(case_endings_edited_record, "to_dict")
            else vars(case_endings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_endings_edited_record": case_endings_edited_record},
    }
    return res


async def delete_case_endings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CaseEndings)
    query = query.filter(and_(models.CaseEndings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        case_endings_deleted = record_to_delete.to_dict()
    else:
        case_endings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_endings_deleted": case_endings_deleted},
    }
    return res


async def post_cases(
    request: Request,
    db: Session,
    raw_data: schemas.PostCases,
):
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    triggered_ending_id: Union[int, float] = raw_data.triggered_ending_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "triggered_ending_id": triggered_ending_id,
    }
    new_cases = models.Cases(**record_to_be_added)
    db.add(new_cases)
    db.commit()
    db.refresh(new_cases)
    cases_inserted_record = new_cases.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cases_inserted_record": cases_inserted_record},
    }
    return res


async def put_cases_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCasesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    triggered_ending_id: Union[int, float] = raw_data.triggered_ending_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Cases)
    query = query.filter(and_(models.Cases.id == id))
    cases_edited_record = query.first()

    if cases_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "triggered_ending_id": triggered_ending_id,
        }.items():
            setattr(cases_edited_record, key, value)

        db.commit()

        db.refresh(cases_edited_record)

        cases_edited_record = (
            cases_edited_record.to_dict()
            if hasattr(cases_edited_record, "to_dict")
            else vars(cases_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cases_edited_record": cases_edited_record},
    }
    return res


async def delete_cases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Cases)
    query = query.filter(and_(models.Cases.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cases_deleted = record_to_delete.to_dict()
    else:
        cases_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cases_deleted": cases_deleted},
    }
    return res


async def get_player_unlocked_endings(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerUnlockedEndings)

    player_unlocked_endings_all = query.all()
    player_unlocked_endings_all = (
        [new_data.to_dict() for new_data in player_unlocked_endings_all]
        if player_unlocked_endings_all
        else player_unlocked_endings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_unlocked_endings_all": player_unlocked_endings_all},
    }
    return res


async def get_player_states(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerStates)

    player_states_all = query.all()
    player_states_all = (
        [new_data.to_dict() for new_data in player_states_all]
        if player_states_all
        else player_states_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_states_all": player_states_all},
    }
    return res


async def get_case_scenes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CaseScenes)
    query = query.filter(and_(models.CaseScenes.id == id))

    case_scenes_one = query.first()

    case_scenes_one = (
        (
            case_scenes_one.to_dict()
            if hasattr(case_scenes_one, "to_dict")
            else vars(case_scenes_one)
        )
        if case_scenes_one
        else case_scenes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_scenes_one": case_scenes_one},
    }
    return res


async def post_case_scenes(
    request: Request,
    db: Session,
    raw_data: schemas.PostCaseScenes,
):
    case_id: Union[int, float] = raw_data.case_id
    title: str = raw_data.title
    description: str = raw_data.description
    scene_type: str = raw_data.scene_type
    background_asset_key: str = raw_data.background_asset_key
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "case_id": case_id,
        "scene_type": scene_type,
        "description": description,
        "is_unlocked": is_unlocked,
        "created_at_dt": created_at_dt,
        "background_asset_key": background_asset_key,
    }
    new_case_scenes = models.CaseScenes(**record_to_be_added)
    db.add(new_case_scenes)
    db.commit()
    db.refresh(new_case_scenes)
    case_scenes_inserted_record = new_case_scenes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_scenes_inserted_record": case_scenes_inserted_record},
    }
    return res


async def put_case_scenes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCaseScenesId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    title: str = raw_data.title
    description: str = raw_data.description
    scene_type: str = raw_data.scene_type
    background_asset_key: str = raw_data.background_asset_key
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CaseScenes)
    query = query.filter(and_(models.CaseScenes.id == id))
    case_scenes_edited_record = query.first()

    if case_scenes_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "case_id": case_id,
            "scene_type": scene_type,
            "description": description,
            "is_unlocked": is_unlocked,
            "created_at_dt": created_at_dt,
            "background_asset_key": background_asset_key,
        }.items():
            setattr(case_scenes_edited_record, key, value)

        db.commit()

        db.refresh(case_scenes_edited_record)

        case_scenes_edited_record = (
            case_scenes_edited_record.to_dict()
            if hasattr(case_scenes_edited_record, "to_dict")
            else vars(case_scenes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_scenes_edited_record": case_scenes_edited_record},
    }
    return res


async def delete_case_scenes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CaseScenes)
    query = query.filter(and_(models.CaseScenes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        case_scenes_deleted = record_to_delete.to_dict()
    else:
        case_scenes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"case_scenes_deleted": case_scenes_deleted},
    }
    return res


async def get_suspects(
    request: Request,
    db: Session,
):

    query = db.query(models.Suspects)

    suspects_all = query.all()
    suspects_all = (
        [new_data.to_dict() for new_data in suspects_all]
        if suspects_all
        else suspects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspects_all": suspects_all},
    }
    return res


async def get_player_unlocked_endings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerUnlockedEndings)
    query = query.filter(and_(models.PlayerUnlockedEndings.id == id))

    player_unlocked_endings_one = query.first()

    player_unlocked_endings_one = (
        (
            player_unlocked_endings_one.to_dict()
            if hasattr(player_unlocked_endings_one, "to_dict")
            else vars(player_unlocked_endings_one)
        )
        if player_unlocked_endings_one
        else player_unlocked_endings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_unlocked_endings_one": player_unlocked_endings_one},
    }
    return res


async def post_player_unlocked_endings(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerUnlockedEndings,
):
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_ending_id: Union[int, float] = raw_data.case_ending_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    record_to_be_added = {
        "case_ending_id": case_ending_id,
        "unlocked_at_dt": unlocked_at_dt,
        "player_state_id": player_state_id,
    }
    new_player_unlocked_endings = models.PlayerUnlockedEndings(**record_to_be_added)
    db.add(new_player_unlocked_endings)
    db.commit()
    db.refresh(new_player_unlocked_endings)
    player_unlocked_endings_inserted_record = new_player_unlocked_endings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_unlocked_endings_inserted_record": player_unlocked_endings_inserted_record
        },
    }
    return res


async def put_player_unlocked_endings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerUnlockedEndingsId,
):
    id: str = raw_data.id
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_ending_id: Union[int, float] = raw_data.case_ending_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    query = db.query(models.PlayerUnlockedEndings)
    query = query.filter(and_(models.PlayerUnlockedEndings.id == id))
    player_unlocked_endings_edited_record = query.first()

    if player_unlocked_endings_edited_record:
        for key, value in {
            "id": id,
            "case_ending_id": case_ending_id,
            "unlocked_at_dt": unlocked_at_dt,
            "player_state_id": player_state_id,
        }.items():
            setattr(player_unlocked_endings_edited_record, key, value)

        db.commit()

        db.refresh(player_unlocked_endings_edited_record)

        player_unlocked_endings_edited_record = (
            player_unlocked_endings_edited_record.to_dict()
            if hasattr(player_unlocked_endings_edited_record, "to_dict")
            else vars(player_unlocked_endings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_unlocked_endings_edited_record": player_unlocked_endings_edited_record
        },
    }
    return res


async def delete_player_unlocked_endings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerUnlockedEndings)
    query = query.filter(and_(models.PlayerUnlockedEndings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_unlocked_endings_deleted = record_to_delete.to_dict()
    else:
        player_unlocked_endings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_unlocked_endings_deleted": player_unlocked_endings_deleted},
    }
    return res


async def get_player_states_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerStates)
    query = query.filter(and_(models.PlayerStates.id == id))

    player_states_one = query.first()

    player_states_one = (
        (
            player_states_one.to_dict()
            if hasattr(player_states_one, "to_dict")
            else vars(player_states_one)
        )
        if player_states_one
        else player_states_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_states_one": player_states_one},
    }
    return res


async def post_player_states(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerStates,
):
    user_id: Union[int, float] = raw_data.user_id
    active_case_id: Union[int, float] = raw_data.active_case_id
    morality_justice: Union[int, float] = raw_data.morality_justice
    morality_corruption: Union[int, float] = raw_data.morality_corruption
    morality_truth: Union[int, float] = raw_data.morality_truth
    morality_deception: Union[int, float] = raw_data.morality_deception
    morality_protection: Union[int, float] = raw_data.morality_protection
    morality_exposure: Union[int, float] = raw_data.morality_exposure
    total_endings_unlocked: Union[int, float] = raw_data.total_endings_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "active_case_id": active_case_id,
        "morality_truth": morality_truth,
        "morality_justice": morality_justice,
        "morality_exposure": morality_exposure,
        "morality_deception": morality_deception,
        "morality_corruption": morality_corruption,
        "morality_protection": morality_protection,
        "total_endings_unlocked": total_endings_unlocked,
    }
    new_player_states = models.PlayerStates(**record_to_be_added)
    db.add(new_player_states)
    db.commit()
    db.refresh(new_player_states)
    player_states_inserted_record = new_player_states.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_states_inserted_record": player_states_inserted_record},
    }
    return res


async def put_player_states_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerStatesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    active_case_id: Union[int, float] = raw_data.active_case_id
    morality_justice: Union[int, float] = raw_data.morality_justice
    morality_corruption: Union[int, float] = raw_data.morality_corruption
    morality_truth: Union[int, float] = raw_data.morality_truth
    morality_deception: Union[int, float] = raw_data.morality_deception
    morality_protection: Union[int, float] = raw_data.morality_protection
    morality_exposure: Union[int, float] = raw_data.morality_exposure
    total_endings_unlocked: Union[int, float] = raw_data.total_endings_unlocked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerStates)
    query = query.filter(and_(models.PlayerStates.id == id))
    player_states_edited_record = query.first()

    if player_states_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "active_case_id": active_case_id,
            "morality_truth": morality_truth,
            "morality_justice": morality_justice,
            "morality_exposure": morality_exposure,
            "morality_deception": morality_deception,
            "morality_corruption": morality_corruption,
            "morality_protection": morality_protection,
            "total_endings_unlocked": total_endings_unlocked,
        }.items():
            setattr(player_states_edited_record, key, value)

        db.commit()

        db.refresh(player_states_edited_record)

        player_states_edited_record = (
            player_states_edited_record.to_dict()
            if hasattr(player_states_edited_record, "to_dict")
            else vars(player_states_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_states_edited_record": player_states_edited_record},
    }
    return res


async def delete_player_states_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerStates)
    query = query.filter(and_(models.PlayerStates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_states_deleted = record_to_delete.to_dict()
    else:
        player_states_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_states_deleted": player_states_deleted},
    }
    return res


async def get_suspect_statements(
    request: Request,
    db: Session,
):

    query = db.query(models.SuspectStatements)

    suspect_statements_all = query.all()
    suspect_statements_all = (
        [new_data.to_dict() for new_data in suspect_statements_all]
        if suspect_statements_all
        else suspect_statements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspect_statements_all": suspect_statements_all},
    }
    return res


async def get_suspect_statements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SuspectStatements)
    query = query.filter(and_(models.SuspectStatements.id == id))

    suspect_statements_one = query.first()

    suspect_statements_one = (
        (
            suspect_statements_one.to_dict()
            if hasattr(suspect_statements_one, "to_dict")
            else vars(suspect_statements_one)
        )
        if suspect_statements_one
        else suspect_statements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspect_statements_one": suspect_statements_one},
    }
    return res


async def post_suspect_statements(
    request: Request,
    db: Session,
    raw_data: schemas.PostSuspectStatements,
):
    suspect_id: Union[int, float] = raw_data.suspect_id
    case_id: Union[int, float] = raw_data.case_id
    statement_text: str = raw_data.statement_text
    is_fabricated: Union[int, float] = raw_data.is_fabricated
    is_misremembered: Union[int, float] = raw_data.is_misremembered
    contradiction_evidence_id: Union[int, float] = raw_data.contradiction_evidence_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "suspect_id": suspect_id,
        "created_at_dt": created_at_dt,
        "is_fabricated": is_fabricated,
        "statement_text": statement_text,
        "is_misremembered": is_misremembered,
        "contradiction_evidence_id": contradiction_evidence_id,
    }
    new_suspect_statements = models.SuspectStatements(**record_to_be_added)
    db.add(new_suspect_statements)
    db.commit()
    db.refresh(new_suspect_statements)
    suspect_statements_inserted_record = new_suspect_statements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "suspect_statements_inserted_record": suspect_statements_inserted_record
        },
    }
    return res


async def put_suspect_statements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSuspectStatementsId,
):
    id: str = raw_data.id
    suspect_id: Union[int, float] = raw_data.suspect_id
    case_id: Union[int, float] = raw_data.case_id
    statement_text: str = raw_data.statement_text
    is_fabricated: Union[int, float] = raw_data.is_fabricated
    is_misremembered: Union[int, float] = raw_data.is_misremembered
    contradiction_evidence_id: Union[int, float] = raw_data.contradiction_evidence_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SuspectStatements)
    query = query.filter(and_(models.SuspectStatements.id == id))
    suspect_statements_edited_record = query.first()

    if suspect_statements_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "suspect_id": suspect_id,
            "created_at_dt": created_at_dt,
            "is_fabricated": is_fabricated,
            "statement_text": statement_text,
            "is_misremembered": is_misremembered,
            "contradiction_evidence_id": contradiction_evidence_id,
        }.items():
            setattr(suspect_statements_edited_record, key, value)

        db.commit()

        db.refresh(suspect_statements_edited_record)

        suspect_statements_edited_record = (
            suspect_statements_edited_record.to_dict()
            if hasattr(suspect_statements_edited_record, "to_dict")
            else vars(suspect_statements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspect_statements_edited_record": suspect_statements_edited_record},
    }
    return res


async def get_dialogue_branches(
    request: Request,
    db: Session,
):

    query = db.query(models.DialogueBranches)

    dialogue_branches_all = query.all()
    dialogue_branches_all = (
        [new_data.to_dict() for new_data in dialogue_branches_all]
        if dialogue_branches_all
        else dialogue_branches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dialogue_branches_all": dialogue_branches_all},
    }
    return res


async def delete_suspect_statements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SuspectStatements)
    query = query.filter(and_(models.SuspectStatements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        suspect_statements_deleted = record_to_delete.to_dict()
    else:
        suspect_statements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspect_statements_deleted": suspect_statements_deleted},
    }
    return res


async def get_player_completed_cases(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerCompletedCases)

    player_completed_cases_all = query.all()
    player_completed_cases_all = (
        [new_data.to_dict() for new_data in player_completed_cases_all]
        if player_completed_cases_all
        else player_completed_cases_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_completed_cases_all": player_completed_cases_all},
    }
    return res


async def get_player_completed_cases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerCompletedCases)
    query = query.filter(and_(models.PlayerCompletedCases.id == id))

    player_completed_cases_one = query.first()

    player_completed_cases_one = (
        (
            player_completed_cases_one.to_dict()
            if hasattr(player_completed_cases_one, "to_dict")
            else vars(player_completed_cases_one)
        )
        if player_completed_cases_one
        else player_completed_cases_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_completed_cases_one": player_completed_cases_one},
    }
    return res


async def post_player_completed_cases(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerCompletedCases,
):
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_id: Union[int, float] = raw_data.case_id
    triggered_ending_id: Union[int, float] = raw_data.triggered_ending_id
    morality_snapshot: str = raw_data.morality_snapshot
    timeline_accuracy_score: Union[int, float] = raw_data.timeline_accuracy_score
    true_events_unlocked: Union[int, float] = raw_data.true_events_unlocked
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "completed_at_dt": completed_at_dt,
        "player_state_id": player_state_id,
        "morality_snapshot": morality_snapshot,
        "triggered_ending_id": triggered_ending_id,
        "true_events_unlocked": true_events_unlocked,
        "timeline_accuracy_score": timeline_accuracy_score,
    }
    new_player_completed_cases = models.PlayerCompletedCases(**record_to_be_added)
    db.add(new_player_completed_cases)
    db.commit()
    db.refresh(new_player_completed_cases)
    player_completed_cases_inserted_record = new_player_completed_cases.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_completed_cases_inserted_record": player_completed_cases_inserted_record
        },
    }
    return res


async def get_player_minigame_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerMinigameAttempts)

    player_minigame_attempts_all = query.all()
    player_minigame_attempts_all = (
        [new_data.to_dict() for new_data in player_minigame_attempts_all]
        if player_minigame_attempts_all
        else player_minigame_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_minigame_attempts_all": player_minigame_attempts_all},
    }
    return res


async def put_player_completed_cases_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerCompletedCasesId,
):
    id: str = raw_data.id
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_id: Union[int, float] = raw_data.case_id
    triggered_ending_id: Union[int, float] = raw_data.triggered_ending_id
    morality_snapshot: str = raw_data.morality_snapshot
    timeline_accuracy_score: Union[int, float] = raw_data.timeline_accuracy_score
    true_events_unlocked: Union[int, float] = raw_data.true_events_unlocked
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.PlayerCompletedCases)
    query = query.filter(and_(models.PlayerCompletedCases.id == id))
    player_completed_cases_edited_record = query.first()

    if player_completed_cases_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "completed_at_dt": completed_at_dt,
            "player_state_id": player_state_id,
            "morality_snapshot": morality_snapshot,
            "triggered_ending_id": triggered_ending_id,
            "true_events_unlocked": true_events_unlocked,
            "timeline_accuracy_score": timeline_accuracy_score,
        }.items():
            setattr(player_completed_cases_edited_record, key, value)

        db.commit()

        db.refresh(player_completed_cases_edited_record)

        player_completed_cases_edited_record = (
            player_completed_cases_edited_record.to_dict()
            if hasattr(player_completed_cases_edited_record, "to_dict")
            else vars(player_completed_cases_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_completed_cases_edited_record": player_completed_cases_edited_record
        },
    }
    return res


async def delete_player_completed_cases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerCompletedCases)
    query = query.filter(and_(models.PlayerCompletedCases.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_completed_cases_deleted = record_to_delete.to_dict()
    else:
        player_completed_cases_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_completed_cases_deleted": player_completed_cases_deleted},
    }
    return res


async def get_dialogue_branches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DialogueBranches)
    query = query.filter(and_(models.DialogueBranches.id == id))

    dialogue_branches_one = query.first()

    dialogue_branches_one = (
        (
            dialogue_branches_one.to_dict()
            if hasattr(dialogue_branches_one, "to_dict")
            else vars(dialogue_branches_one)
        )
        if dialogue_branches_one
        else dialogue_branches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dialogue_branches_one": dialogue_branches_one},
    }
    return res


async def post_dialogue_branches(
    request: Request,
    db: Session,
    raw_data: schemas.PostDialogueBranches,
):
    suspect_id: Union[int, float] = raw_data.suspect_id
    parent_branch_id: Union[int, float] = raw_data.parent_branch_id
    prompt_text: str = raw_data.prompt_text
    response_text: str = raw_data.response_text
    morality_tag: str = raw_data.morality_tag
    morality_justice_delta: Union[int, float] = raw_data.morality_justice_delta
    morality_corruption_delta: Union[int, float] = raw_data.morality_corruption_delta
    morality_truth_delta: Union[int, float] = raw_data.morality_truth_delta
    morality_deception_delta: Union[int, float] = raw_data.morality_deception_delta
    morality_protection_delta: Union[int, float] = raw_data.morality_protection_delta
    morality_exposure_delta: Union[int, float] = raw_data.morality_exposure_delta
    stress_delta: Union[int, float] = raw_data.stress_delta
    trust_delta: Union[int, float] = raw_data.trust_delta
    required_evidence_id: Union[int, float] = raw_data.required_evidence_id
    required_min_trust: Union[int, float] = raw_data.required_min_trust
    required_max_stress: Union[int, float] = raw_data.required_max_stress
    unlocks_statement_id: Union[int, float] = raw_data.unlocks_statement_id
    is_locked_after_use: Union[int, float] = raw_data.is_locked_after_use
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "suspect_id": suspect_id,
        "prompt_text": prompt_text,
        "trust_delta": trust_delta,
        "morality_tag": morality_tag,
        "stress_delta": stress_delta,
        "created_at_dt": created_at_dt,
        "response_text": response_text,
        "parent_branch_id": parent_branch_id,
        "required_min_trust": required_min_trust,
        "is_locked_after_use": is_locked_after_use,
        "required_max_stress": required_max_stress,
        "morality_truth_delta": morality_truth_delta,
        "required_evidence_id": required_evidence_id,
        "unlocks_statement_id": unlocks_statement_id,
        "morality_justice_delta": morality_justice_delta,
        "morality_exposure_delta": morality_exposure_delta,
        "morality_deception_delta": morality_deception_delta,
        "morality_corruption_delta": morality_corruption_delta,
        "morality_protection_delta": morality_protection_delta,
    }
    new_dialogue_branches = models.DialogueBranches(**record_to_be_added)
    db.add(new_dialogue_branches)
    db.commit()
    db.refresh(new_dialogue_branches)
    dialogue_branches_inserted_record = new_dialogue_branches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "dialogue_branches_inserted_record": dialogue_branches_inserted_record
        },
    }
    return res


async def get_evidence_connections(
    request: Request,
    db: Session,
):

    query = db.query(models.EvidenceConnections)

    evidence_connections_all = query.all()
    evidence_connections_all = (
        [new_data.to_dict() for new_data in evidence_connections_all]
        if evidence_connections_all
        else evidence_connections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_connections_all": evidence_connections_all},
    }
    return res


async def put_dialogue_branches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDialogueBranchesId,
):
    id: str = raw_data.id
    suspect_id: Union[int, float] = raw_data.suspect_id
    parent_branch_id: Union[int, float] = raw_data.parent_branch_id
    prompt_text: str = raw_data.prompt_text
    response_text: str = raw_data.response_text
    morality_tag: str = raw_data.morality_tag
    morality_justice_delta: Union[int, float] = raw_data.morality_justice_delta
    morality_corruption_delta: Union[int, float] = raw_data.morality_corruption_delta
    morality_truth_delta: Union[int, float] = raw_data.morality_truth_delta
    morality_deception_delta: Union[int, float] = raw_data.morality_deception_delta
    morality_protection_delta: Union[int, float] = raw_data.morality_protection_delta
    morality_exposure_delta: Union[int, float] = raw_data.morality_exposure_delta
    stress_delta: Union[int, float] = raw_data.stress_delta
    trust_delta: Union[int, float] = raw_data.trust_delta
    required_evidence_id: Union[int, float] = raw_data.required_evidence_id
    required_min_trust: Union[int, float] = raw_data.required_min_trust
    required_max_stress: Union[int, float] = raw_data.required_max_stress
    unlocks_statement_id: Union[int, float] = raw_data.unlocks_statement_id
    is_locked_after_use: Union[int, float] = raw_data.is_locked_after_use
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DialogueBranches)
    query = query.filter(and_(models.DialogueBranches.id == id))
    dialogue_branches_edited_record = query.first()

    if dialogue_branches_edited_record:
        for key, value in {
            "id": id,
            "suspect_id": suspect_id,
            "prompt_text": prompt_text,
            "trust_delta": trust_delta,
            "morality_tag": morality_tag,
            "stress_delta": stress_delta,
            "created_at_dt": created_at_dt,
            "response_text": response_text,
            "parent_branch_id": parent_branch_id,
            "required_min_trust": required_min_trust,
            "is_locked_after_use": is_locked_after_use,
            "required_max_stress": required_max_stress,
            "morality_truth_delta": morality_truth_delta,
            "required_evidence_id": required_evidence_id,
            "unlocks_statement_id": unlocks_statement_id,
            "morality_justice_delta": morality_justice_delta,
            "morality_exposure_delta": morality_exposure_delta,
            "morality_deception_delta": morality_deception_delta,
            "morality_corruption_delta": morality_corruption_delta,
            "morality_protection_delta": morality_protection_delta,
        }.items():
            setattr(dialogue_branches_edited_record, key, value)

        db.commit()

        db.refresh(dialogue_branches_edited_record)

        dialogue_branches_edited_record = (
            dialogue_branches_edited_record.to_dict()
            if hasattr(dialogue_branches_edited_record, "to_dict")
            else vars(dialogue_branches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dialogue_branches_edited_record": dialogue_branches_edited_record},
    }
    return res


async def delete_dialogue_branches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DialogueBranches)
    query = query.filter(and_(models.DialogueBranches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dialogue_branches_deleted = record_to_delete.to_dict()
    else:
        dialogue_branches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dialogue_branches_deleted": dialogue_branches_deleted},
    }
    return res


async def get_evidence_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EvidenceConnections)
    query = query.filter(and_(models.EvidenceConnections.id == id))

    evidence_connections_one = query.first()

    evidence_connections_one = (
        (
            evidence_connections_one.to_dict()
            if hasattr(evidence_connections_one, "to_dict")
            else vars(evidence_connections_one)
        )
        if evidence_connections_one
        else evidence_connections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_connections_one": evidence_connections_one},
    }
    return res


async def post_evidence_connections(
    request: Request,
    db: Session,
    raw_data: schemas.PostEvidenceConnections,
):
    evidence_id: Union[int, float] = raw_data.evidence_id
    connected_evidence_id: Union[int, float] = raw_data.connected_evidence_id
    connection_type: str = raw_data.connection_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "evidence_id": evidence_id,
        "created_at_dt": created_at_dt,
        "connection_type": connection_type,
        "connected_evidence_id": connected_evidence_id,
    }
    new_evidence_connections = models.EvidenceConnections(**record_to_be_added)
    db.add(new_evidence_connections)
    db.commit()
    db.refresh(new_evidence_connections)
    evidence_connections_inserted_record = new_evidence_connections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "evidence_connections_inserted_record": evidence_connections_inserted_record
        },
    }
    return res


async def put_evidence_connections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEvidenceConnectionsId,
):
    id: str = raw_data.id
    evidence_id: Union[int, float] = raw_data.evidence_id
    connected_evidence_id: Union[int, float] = raw_data.connected_evidence_id
    connection_type: str = raw_data.connection_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EvidenceConnections)
    query = query.filter(and_(models.EvidenceConnections.id == id))
    evidence_connections_edited_record = query.first()

    if evidence_connections_edited_record:
        for key, value in {
            "id": id,
            "evidence_id": evidence_id,
            "created_at_dt": created_at_dt,
            "connection_type": connection_type,
            "connected_evidence_id": connected_evidence_id,
        }.items():
            setattr(evidence_connections_edited_record, key, value)

        db.commit()

        db.refresh(evidence_connections_edited_record)

        evidence_connections_edited_record = (
            evidence_connections_edited_record.to_dict()
            if hasattr(evidence_connections_edited_record, "to_dict")
            else vars(evidence_connections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "evidence_connections_edited_record": evidence_connections_edited_record
        },
    }
    return res


async def delete_evidence_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EvidenceConnections)
    query = query.filter(and_(models.EvidenceConnections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        evidence_connections_deleted = record_to_delete.to_dict()
    else:
        evidence_connections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_connections_deleted": evidence_connections_deleted},
    }
    return res


async def get_forensic_minigames(
    request: Request,
    db: Session,
):

    query = db.query(models.ForensicMinigames)

    forensic_minigames_all = query.all()
    forensic_minigames_all = (
        [new_data.to_dict() for new_data in forensic_minigames_all]
        if forensic_minigames_all
        else forensic_minigames_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forensic_minigames_all": forensic_minigames_all},
    }
    return res


async def get_forensic_minigames_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ForensicMinigames)
    query = query.filter(and_(models.ForensicMinigames.id == id))

    forensic_minigames_one = query.first()

    forensic_minigames_one = (
        (
            forensic_minigames_one.to_dict()
            if hasattr(forensic_minigames_one, "to_dict")
            else vars(forensic_minigames_one)
        )
        if forensic_minigames_one
        else forensic_minigames_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forensic_minigames_one": forensic_minigames_one},
    }
    return res


async def post_forensic_minigames(
    request: Request,
    db: Session,
    raw_data: schemas.PostForensicMinigames,
):
    case_id: Union[int, float] = raw_data.case_id
    evidence_id: Union[int, float] = raw_data.evidence_id
    minigame_type: str = raw_data.minigame_type
    difficulty_level: Union[int, float] = raw_data.difficulty_level
    puzzle_data: str = raw_data.puzzle_data
    solution_data: str = raw_data.solution_data
    is_optional: Union[int, float] = raw_data.is_optional
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "evidence_id": evidence_id,
        "is_optional": is_optional,
        "puzzle_data": puzzle_data,
        "created_at_dt": created_at_dt,
        "minigame_type": minigame_type,
        "solution_data": solution_data,
        "difficulty_level": difficulty_level,
    }
    new_forensic_minigames = models.ForensicMinigames(**record_to_be_added)
    db.add(new_forensic_minigames)
    db.commit()
    db.refresh(new_forensic_minigames)
    forensic_minigames_inserted_record = new_forensic_minigames.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "forensic_minigames_inserted_record": forensic_minigames_inserted_record
        },
    }
    return res


async def put_forensic_minigames_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutForensicMinigamesId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    evidence_id: Union[int, float] = raw_data.evidence_id
    minigame_type: str = raw_data.minigame_type
    difficulty_level: Union[int, float] = raw_data.difficulty_level
    puzzle_data: str = raw_data.puzzle_data
    solution_data: str = raw_data.solution_data
    is_optional: Union[int, float] = raw_data.is_optional
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ForensicMinigames)
    query = query.filter(and_(models.ForensicMinigames.id == id))
    forensic_minigames_edited_record = query.first()

    if forensic_minigames_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "evidence_id": evidence_id,
            "is_optional": is_optional,
            "puzzle_data": puzzle_data,
            "created_at_dt": created_at_dt,
            "minigame_type": minigame_type,
            "solution_data": solution_data,
            "difficulty_level": difficulty_level,
        }.items():
            setattr(forensic_minigames_edited_record, key, value)

        db.commit()

        db.refresh(forensic_minigames_edited_record)

        forensic_minigames_edited_record = (
            forensic_minigames_edited_record.to_dict()
            if hasattr(forensic_minigames_edited_record, "to_dict")
            else vars(forensic_minigames_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forensic_minigames_edited_record": forensic_minigames_edited_record},
    }
    return res


async def get_cross_case_consequence_flags(
    request: Request,
    db: Session,
):

    query = db.query(models.CrossCaseConsequenceFlags)

    cross_case_consequence_flags_all = query.all()
    cross_case_consequence_flags_all = (
        [new_data.to_dict() for new_data in cross_case_consequence_flags_all]
        if cross_case_consequence_flags_all
        else cross_case_consequence_flags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cross_case_consequence_flags_all": cross_case_consequence_flags_all},
    }
    return res


async def delete_forensic_minigames_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ForensicMinigames)
    query = query.filter(and_(models.ForensicMinigames.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        forensic_minigames_deleted = record_to_delete.to_dict()
    else:
        forensic_minigames_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"forensic_minigames_deleted": forensic_minigames_deleted},
    }
    return res


async def get_evidence_board_connections(
    request: Request,
    db: Session,
):

    query = db.query(models.EvidenceBoardConnections)

    evidence_board_connections_all = query.all()
    evidence_board_connections_all = (
        [new_data.to_dict() for new_data in evidence_board_connections_all]
        if evidence_board_connections_all
        else evidence_board_connections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_board_connections_all": evidence_board_connections_all},
    }
    return res


async def get_evidence_board_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EvidenceBoardConnections)
    query = query.filter(and_(models.EvidenceBoardConnections.id == id))

    evidence_board_connections_one = query.first()

    evidence_board_connections_one = (
        (
            evidence_board_connections_one.to_dict()
            if hasattr(evidence_board_connections_one, "to_dict")
            else vars(evidence_board_connections_one)
        )
        if evidence_board_connections_one
        else evidence_board_connections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"evidence_board_connections_one": evidence_board_connections_one},
    }
    return res


async def post_evidence_board_connections(
    request: Request,
    db: Session,
    raw_data: schemas.PostEvidenceBoardConnections,
):
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_id: Union[int, float] = raw_data.case_id
    source_evidence_id: Union[int, float] = raw_data.source_evidence_id
    target_evidence_id: Union[int, float] = raw_data.target_evidence_id
    connection_label: str = raw_data.connection_label
    string_color: str = raw_data.string_color
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "string_color": string_color,
        "created_at_dt": created_at_dt,
        "player_state_id": player_state_id,
        "connection_label": connection_label,
        "source_evidence_id": source_evidence_id,
        "target_evidence_id": target_evidence_id,
    }
    new_evidence_board_connections = models.EvidenceBoardConnections(
        **record_to_be_added
    )
    db.add(new_evidence_board_connections)
    db.commit()
    db.refresh(new_evidence_board_connections)
    evidence_board_connections_inserted_record = (
        new_evidence_board_connections.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "evidence_board_connections_inserted_record": evidence_board_connections_inserted_record
        },
    }
    return res


async def get_timeline_events(
    request: Request,
    db: Session,
):

    query = db.query(models.TimelineEvents)

    timeline_events_all = query.all()
    timeline_events_all = (
        [new_data.to_dict() for new_data in timeline_events_all]
        if timeline_events_all
        else timeline_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_all": timeline_events_all},
    }
    return res


async def get_player_minigame_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerMinigameAttempts)
    query = query.filter(and_(models.PlayerMinigameAttempts.id == id))

    player_minigame_attempts_one = query.first()

    player_minigame_attempts_one = (
        (
            player_minigame_attempts_one.to_dict()
            if hasattr(player_minigame_attempts_one, "to_dict")
            else vars(player_minigame_attempts_one)
        )
        if player_minigame_attempts_one
        else player_minigame_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_minigame_attempts_one": player_minigame_attempts_one},
    }
    return res


async def post_player_minigame_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerMinigameAttempts,
):
    player_state_id: Union[int, float] = raw_data.player_state_id
    minigame_id: Union[int, float] = raw_data.minigame_id
    attempt_data: str = raw_data.attempt_data
    is_successful: Union[int, float] = raw_data.is_successful
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "minigame_id": minigame_id,
        "attempt_data": attempt_data,
        "is_successful": is_successful,
        "attempted_at_dt": attempted_at_dt,
        "player_state_id": player_state_id,
    }
    new_player_minigame_attempts = models.PlayerMinigameAttempts(**record_to_be_added)
    db.add(new_player_minigame_attempts)
    db.commit()
    db.refresh(new_player_minigame_attempts)
    player_minigame_attempts_inserted_record = new_player_minigame_attempts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_minigame_attempts_inserted_record": player_minigame_attempts_inserted_record
        },
    }
    return res


async def put_player_minigame_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerMinigameAttemptsId,
):
    id: str = raw_data.id
    player_state_id: Union[int, float] = raw_data.player_state_id
    minigame_id: Union[int, float] = raw_data.minigame_id
    attempt_data: str = raw_data.attempt_data
    is_successful: Union[int, float] = raw_data.is_successful
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.PlayerMinigameAttempts)
    query = query.filter(and_(models.PlayerMinigameAttempts.id == id))
    player_minigame_attempts_edited_record = query.first()

    if player_minigame_attempts_edited_record:
        for key, value in {
            "id": id,
            "minigame_id": minigame_id,
            "attempt_data": attempt_data,
            "is_successful": is_successful,
            "attempted_at_dt": attempted_at_dt,
            "player_state_id": player_state_id,
        }.items():
            setattr(player_minigame_attempts_edited_record, key, value)

        db.commit()

        db.refresh(player_minigame_attempts_edited_record)

        player_minigame_attempts_edited_record = (
            player_minigame_attempts_edited_record.to_dict()
            if hasattr(player_minigame_attempts_edited_record, "to_dict")
            else vars(player_minigame_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_minigame_attempts_edited_record": player_minigame_attempts_edited_record
        },
    }
    return res


async def delete_player_minigame_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerMinigameAttempts)
    query = query.filter(and_(models.PlayerMinigameAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_minigame_attempts_deleted = record_to_delete.to_dict()
    else:
        player_minigame_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_minigame_attempts_deleted": player_minigame_attempts_deleted},
    }
    return res


async def get_cross_case_consequence_flags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrossCaseConsequenceFlags)
    query = query.filter(and_(models.CrossCaseConsequenceFlags.id == id))

    cross_case_consequence_flags_one = query.first()

    cross_case_consequence_flags_one = (
        (
            cross_case_consequence_flags_one.to_dict()
            if hasattr(cross_case_consequence_flags_one, "to_dict")
            else vars(cross_case_consequence_flags_one)
        )
        if cross_case_consequence_flags_one
        else cross_case_consequence_flags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cross_case_consequence_flags_one": cross_case_consequence_flags_one},
    }
    return res


async def post_cross_case_consequence_flags(
    request: Request,
    db: Session,
    raw_data: schemas.PostCrossCaseConsequenceFlags,
):
    player_state_id: Union[int, float] = raw_data.player_state_id
    source_case_id: Union[int, float] = raw_data.source_case_id
    target_case_id: Union[int, float] = raw_data.target_case_id
    flag_key: str = raw_data.flag_key
    flag_value: str = raw_data.flag_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "flag_key": flag_key,
        "flag_value": flag_value,
        "created_at_dt": created_at_dt,
        "source_case_id": source_case_id,
        "target_case_id": target_case_id,
        "player_state_id": player_state_id,
    }
    new_cross_case_consequence_flags = models.CrossCaseConsequenceFlags(
        **record_to_be_added
    )
    db.add(new_cross_case_consequence_flags)
    db.commit()
    db.refresh(new_cross_case_consequence_flags)
    cross_case_consequence_flags_inserted_record = (
        new_cross_case_consequence_flags.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cross_case_consequence_flags_inserted_record": cross_case_consequence_flags_inserted_record
        },
    }
    return res


async def put_cross_case_consequence_flags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCrossCaseConsequenceFlagsId,
):
    id: str = raw_data.id
    player_state_id: Union[int, float] = raw_data.player_state_id
    source_case_id: Union[int, float] = raw_data.source_case_id
    target_case_id: Union[int, float] = raw_data.target_case_id
    flag_key: str = raw_data.flag_key
    flag_value: str = raw_data.flag_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CrossCaseConsequenceFlags)
    query = query.filter(and_(models.CrossCaseConsequenceFlags.id == id))
    cross_case_consequence_flags_edited_record = query.first()

    if cross_case_consequence_flags_edited_record:
        for key, value in {
            "id": id,
            "flag_key": flag_key,
            "flag_value": flag_value,
            "created_at_dt": created_at_dt,
            "source_case_id": source_case_id,
            "target_case_id": target_case_id,
            "player_state_id": player_state_id,
        }.items():
            setattr(cross_case_consequence_flags_edited_record, key, value)

        db.commit()

        db.refresh(cross_case_consequence_flags_edited_record)

        cross_case_consequence_flags_edited_record = (
            cross_case_consequence_flags_edited_record.to_dict()
            if hasattr(cross_case_consequence_flags_edited_record, "to_dict")
            else vars(cross_case_consequence_flags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cross_case_consequence_flags_edited_record": cross_case_consequence_flags_edited_record
        },
    }
    return res


async def delete_cross_case_consequence_flags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrossCaseConsequenceFlags)
    query = query.filter(and_(models.CrossCaseConsequenceFlags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cross_case_consequence_flags_deleted = record_to_delete.to_dict()
    else:
        cross_case_consequence_flags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cross_case_consequence_flags_deleted": cross_case_consequence_flags_deleted
        },
    }
    return res


async def put_evidence_board_connections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEvidenceBoardConnectionsId,
):
    id: str = raw_data.id
    player_state_id: Union[int, float] = raw_data.player_state_id
    case_id: Union[int, float] = raw_data.case_id
    source_evidence_id: Union[int, float] = raw_data.source_evidence_id
    target_evidence_id: Union[int, float] = raw_data.target_evidence_id
    connection_label: str = raw_data.connection_label
    string_color: str = raw_data.string_color
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EvidenceBoardConnections)
    query = query.filter(and_(models.EvidenceBoardConnections.id == id))
    evidence_board_connections_edited_record = query.first()

    if evidence_board_connections_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "string_color": string_color,
            "created_at_dt": created_at_dt,
            "player_state_id": player_state_id,
            "connection_label": connection_label,
            "source_evidence_id": source_evidence_id,
            "target_evidence_id": target_evidence_id,
        }.items():
            setattr(evidence_board_connections_edited_record, key, value)

        db.commit()

        db.refresh(evidence_board_connections_edited_record)

        evidence_board_connections_edited_record = (
            evidence_board_connections_edited_record.to_dict()
            if hasattr(evidence_board_connections_edited_record, "to_dict")
            else vars(evidence_board_connections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "evidence_board_connections_edited_record": evidence_board_connections_edited_record
        },
    }
    return res


async def delete_evidence_board_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EvidenceBoardConnections)
    query = query.filter(and_(models.EvidenceBoardConnections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        evidence_board_connections_deleted = record_to_delete.to_dict()
    else:
        evidence_board_connections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "evidence_board_connections_deleted": evidence_board_connections_deleted
        },
    }
    return res


async def get_timeline_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimelineEvents)
    query = query.filter(and_(models.TimelineEvents.id == id))

    timeline_events_one = query.first()

    timeline_events_one = (
        (
            timeline_events_one.to_dict()
            if hasattr(timeline_events_one, "to_dict")
            else vars(timeline_events_one)
        )
        if timeline_events_one
        else timeline_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_one": timeline_events_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def post_timeline_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostTimelineEvents,
):
    case_id: Union[int, float] = raw_data.case_id
    event_label: str = raw_data.event_label
    event_description: str = raw_data.event_description
    true_chronological_order: Union[int, float] = raw_data.true_chronological_order
    source_evidence_id: Union[int, float] = raw_data.source_evidence_id
    source_suspect_id: Union[int, float] = raw_data.source_suspect_id
    is_contradicted: Union[int, float] = raw_data.is_contradicted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "case_id": case_id,
        "event_label": event_label,
        "created_at_dt": created_at_dt,
        "is_contradicted": is_contradicted,
        "event_description": event_description,
        "source_suspect_id": source_suspect_id,
        "source_evidence_id": source_evidence_id,
        "true_chronological_order": true_chronological_order,
    }
    new_timeline_events = models.TimelineEvents(**record_to_be_added)
    db.add(new_timeline_events)
    db.commit()
    db.refresh(new_timeline_events)
    timeline_events_inserted_record = new_timeline_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_inserted_record": timeline_events_inserted_record},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_timeline_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTimelineEventsId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    event_label: str = raw_data.event_label
    event_description: str = raw_data.event_description
    true_chronological_order: Union[int, float] = raw_data.true_chronological_order
    source_evidence_id: Union[int, float] = raw_data.source_evidence_id
    source_suspect_id: Union[int, float] = raw_data.source_suspect_id
    is_contradicted: Union[int, float] = raw_data.is_contradicted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TimelineEvents)
    query = query.filter(and_(models.TimelineEvents.id == id))
    timeline_events_edited_record = query.first()

    if timeline_events_edited_record:
        for key, value in {
            "id": id,
            "case_id": case_id,
            "event_label": event_label,
            "created_at_dt": created_at_dt,
            "is_contradicted": is_contradicted,
            "event_description": event_description,
            "source_suspect_id": source_suspect_id,
            "source_evidence_id": source_evidence_id,
            "true_chronological_order": true_chronological_order,
        }.items():
            setattr(timeline_events_edited_record, key, value)

        db.commit()

        db.refresh(timeline_events_edited_record)

        timeline_events_edited_record = (
            timeline_events_edited_record.to_dict()
            if hasattr(timeline_events_edited_record, "to_dict")
            else vars(timeline_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_edited_record": timeline_events_edited_record},
    }
    return res


async def delete_timeline_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TimelineEvents)
    query = query.filter(and_(models.TimelineEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        timeline_events_deleted = record_to_delete.to_dict()
    else:
        timeline_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timeline_events_deleted": timeline_events_deleted},
    }
    return res


async def get_suspects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suspects)
    query = query.filter(and_(models.Suspects.id == id))

    suspects_one = query.first()

    suspects_one = (
        (
            suspects_one.to_dict()
            if hasattr(suspects_one, "to_dict")
            else vars(suspects_one)
        )
        if suspects_one
        else suspects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspects_one": suspects_one},
    }
    return res


async def post_suspects(
    request: Request,
    db: Session,
    raw_data: schemas.PostSuspects,
):
    case_id: Union[int, float] = raw_data.case_id
    name: str = raw_data.name
    stress_level: Union[int, float] = raw_data.stress_level
    trust_level: Union[int, float] = raw_data.trust_level
    is_guilty: Union[int, float] = raw_data.is_guilty
    psychological_profile: str = raw_data.psychological_profile
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "case_id": case_id,
        "is_guilty": is_guilty,
        "trust_level": trust_level,
        "stress_level": stress_level,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "psychological_profile": psychological_profile,
    }
    new_suspects = models.Suspects(**record_to_be_added)
    db.add(new_suspects)
    db.commit()
    db.refresh(new_suspects)
    suspects_inserted_record = new_suspects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspects_inserted_record": suspects_inserted_record},
    }
    return res


async def put_suspects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSuspectsId,
):
    id: str = raw_data.id
    case_id: Union[int, float] = raw_data.case_id
    name: str = raw_data.name
    stress_level: Union[int, float] = raw_data.stress_level
    trust_level: Union[int, float] = raw_data.trust_level
    is_guilty: Union[int, float] = raw_data.is_guilty
    psychological_profile: str = raw_data.psychological_profile
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Suspects)
    query = query.filter(and_(models.Suspects.id == id))
    suspects_edited_record = query.first()

    if suspects_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "case_id": case_id,
            "is_guilty": is_guilty,
            "trust_level": trust_level,
            "stress_level": stress_level,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "psychological_profile": psychological_profile,
        }.items():
            setattr(suspects_edited_record, key, value)

        db.commit()

        db.refresh(suspects_edited_record)

        suspects_edited_record = (
            suspects_edited_record.to_dict()
            if hasattr(suspects_edited_record, "to_dict")
            else vars(suspects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspects_edited_record": suspects_edited_record},
    }
    return res


async def delete_suspects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suspects)
    query = query.filter(and_(models.Suspects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        suspects_deleted = record_to_delete.to_dict()
    else:
        suspects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suspects_deleted": suspects_deleted},
    }
    return res
