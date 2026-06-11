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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_study_groups(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyGroups)

    study_groups_all = query.all()
    study_groups_all = (
        [new_data.to_dict() for new_data in study_groups_all]
        if study_groups_all
        else study_groups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_groups_all": study_groups_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    courses: str = raw_data.courses
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "bio": bio,
        "name": name,
        "courses": courses,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    courses: str = raw_data.courses
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "name": name,
            "courses": courses,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def get_group_memberships(
    request: Request,
    db: Session,
):

    query = db.query(models.GroupMemberships)

    group_memberships_all = query.all()
    group_memberships_all = (
        [new_data.to_dict() for new_data in group_memberships_all]
        if group_memberships_all
        else group_memberships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_memberships_all": group_memberships_all},
    }
    return res


async def get_group_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GroupMemberships)
    query = query.filter(and_(models.GroupMemberships.id == id))

    group_memberships_one = query.first()

    group_memberships_one = (
        (
            group_memberships_one.to_dict()
            if hasattr(group_memberships_one, "to_dict")
            else vars(group_memberships_one)
        )
        if group_memberships_one
        else group_memberships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_memberships_one": group_memberships_one},
    }
    return res


async def post_group_memberships(
    request: Request,
    db: Session,
    raw_data: schemas.PostGroupMemberships,
):
    user_id: Union[int, float] = raw_data.user_id
    group_id: Union[int, float] = raw_data.group_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    sessions_attended: Union[int, float] = raw_data.sessions_attended
    resources_contributed: Union[int, float] = raw_data.resources_contributed
    discussion_posts_count: Union[int, float] = raw_data.discussion_posts_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "group_id": group_id,
        "joined_at_dt": joined_at_dt,
        "created_at_dt": created_at_dt,
        "sessions_attended": sessions_attended,
        "resources_contributed": resources_contributed,
        "discussion_posts_count": discussion_posts_count,
    }
    new_group_memberships = models.GroupMemberships(**record_to_be_added)
    db.add(new_group_memberships)
    db.commit()
    db.refresh(new_group_memberships)
    group_memberships_inserted_record = new_group_memberships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "group_memberships_inserted_record": group_memberships_inserted_record
        },
    }
    return res


async def get_study_groups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyGroups)
    query = query.filter(and_(models.StudyGroups.id == id))

    study_groups_one = query.first()

    study_groups_one = (
        (
            study_groups_one.to_dict()
            if hasattr(study_groups_one, "to_dict")
            else vars(study_groups_one)
        )
        if study_groups_one
        else study_groups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_groups_one": study_groups_one},
    }
    return res


async def post_study_groups(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyGroups,
):
    name: str = raw_data.name
    description: str = raw_data.description
    subject_category: str = raw_data.subject_category
    privacy: str = raw_data.privacy
    invite_code: str = raw_data.invite_code
    is_archived: Union[int, float] = raw_data.is_archived
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "privacy": privacy,
        "created_by": created_by,
        "description": description,
        "invite_code": invite_code,
        "is_archived": is_archived,
        "created_at_dt": created_at_dt,
        "subject_category": subject_category,
    }
    new_study_groups = models.StudyGroups(**record_to_be_added)
    db.add(new_study_groups)
    db.commit()
    db.refresh(new_study_groups)
    study_groups_inserted_record = new_study_groups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_groups_inserted_record": study_groups_inserted_record},
    }
    return res


async def put_study_groups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyGroupsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    subject_category: str = raw_data.subject_category
    privacy: str = raw_data.privacy
    invite_code: str = raw_data.invite_code
    is_archived: Union[int, float] = raw_data.is_archived
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudyGroups)
    query = query.filter(and_(models.StudyGroups.id == id))
    study_groups_edited_record = query.first()

    if study_groups_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "privacy": privacy,
            "created_by": created_by,
            "description": description,
            "invite_code": invite_code,
            "is_archived": is_archived,
            "created_at_dt": created_at_dt,
            "subject_category": subject_category,
        }.items():
            setattr(study_groups_edited_record, key, value)

        db.commit()

        db.refresh(study_groups_edited_record)

        study_groups_edited_record = (
            study_groups_edited_record.to_dict()
            if hasattr(study_groups_edited_record, "to_dict")
            else vars(study_groups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_groups_edited_record": study_groups_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def put_group_memberships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGroupMembershipsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    group_id: Union[int, float] = raw_data.group_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    sessions_attended: Union[int, float] = raw_data.sessions_attended
    resources_contributed: Union[int, float] = raw_data.resources_contributed
    discussion_posts_count: Union[int, float] = raw_data.discussion_posts_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GroupMemberships)
    query = query.filter(and_(models.GroupMemberships.id == id))
    group_memberships_edited_record = query.first()

    if group_memberships_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "group_id": group_id,
            "joined_at_dt": joined_at_dt,
            "created_at_dt": created_at_dt,
            "sessions_attended": sessions_attended,
            "resources_contributed": resources_contributed,
            "discussion_posts_count": discussion_posts_count,
        }.items():
            setattr(group_memberships_edited_record, key, value)

        db.commit()

        db.refresh(group_memberships_edited_record)

        group_memberships_edited_record = (
            group_memberships_edited_record.to_dict()
            if hasattr(group_memberships_edited_record, "to_dict")
            else vars(group_memberships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_memberships_edited_record": group_memberships_edited_record},
    }
    return res


async def delete_group_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GroupMemberships)
    query = query.filter(and_(models.GroupMemberships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        group_memberships_deleted = record_to_delete.to_dict()
    else:
        group_memberships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"group_memberships_deleted": group_memberships_deleted},
    }
    return res


async def get_discussion_threads(
    request: Request,
    db: Session,
):

    query = db.query(models.DiscussionThreads)

    discussion_threads_all = query.all()
    discussion_threads_all = (
        [new_data.to_dict() for new_data in discussion_threads_all]
        if discussion_threads_all
        else discussion_threads_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discussion_threads_all": discussion_threads_all},
    }
    return res


async def get_discussion_threads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiscussionThreads)
    query = query.filter(and_(models.DiscussionThreads.id == id))

    discussion_threads_one = query.first()

    discussion_threads_one = (
        (
            discussion_threads_one.to_dict()
            if hasattr(discussion_threads_one, "to_dict")
            else vars(discussion_threads_one)
        )
        if discussion_threads_one
        else discussion_threads_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discussion_threads_one": discussion_threads_one},
    }
    return res


async def post_discussion_threads(
    request: Request,
    db: Session,
    raw_data: schemas.PostDiscussionThreads,
):
    group_id: Union[int, float] = raw_data.group_id
    created_by: Union[int, float] = raw_data.created_by
    title: str = raw_data.title
    body: str = raw_data.body
    topic_tag: str = raw_data.topic_tag
    is_pinned: Union[int, float] = raw_data.is_pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "group_id": group_id,
        "is_pinned": is_pinned,
        "topic_tag": topic_tag,
        "created_by": created_by,
        "created_at_dt": created_at_dt,
    }
    new_discussion_threads = models.DiscussionThreads(**record_to_be_added)
    db.add(new_discussion_threads)
    db.commit()
    db.refresh(new_discussion_threads)
    discussion_threads_inserted_record = new_discussion_threads.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "discussion_threads_inserted_record": discussion_threads_inserted_record
        },
    }
    return res


async def put_discussion_threads_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDiscussionThreadsId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    created_by: Union[int, float] = raw_data.created_by
    title: str = raw_data.title
    body: str = raw_data.body
    topic_tag: str = raw_data.topic_tag
    is_pinned: Union[int, float] = raw_data.is_pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DiscussionThreads)
    query = query.filter(and_(models.DiscussionThreads.id == id))
    discussion_threads_edited_record = query.first()

    if discussion_threads_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "group_id": group_id,
            "is_pinned": is_pinned,
            "topic_tag": topic_tag,
            "created_by": created_by,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(discussion_threads_edited_record, key, value)

        db.commit()

        db.refresh(discussion_threads_edited_record)

        discussion_threads_edited_record = (
            discussion_threads_edited_record.to_dict()
            if hasattr(discussion_threads_edited_record, "to_dict")
            else vars(discussion_threads_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discussion_threads_edited_record": discussion_threads_edited_record},
    }
    return res


async def delete_study_groups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyGroups)
    query = query.filter(and_(models.StudyGroups.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_groups_deleted = record_to_delete.to_dict()
    else:
        study_groups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_groups_deleted": study_groups_deleted},
    }
    return res


async def delete_discussion_threads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiscussionThreads)
    query = query.filter(and_(models.DiscussionThreads.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        discussion_threads_deleted = record_to_delete.to_dict()
    else:
        discussion_threads_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discussion_threads_deleted": discussion_threads_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJha3NoYW5zaHNzajVAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiZWE3ZDk3NDAzOWVlNGI4OWJlNDdkOTQ0ZTAxOWQ5MzciLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQWtzaGFuc2hHdXNhaW4iLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE3ODcyNjEsICJleHBpcnlfdGltZSI6IDE3ODE3ODcyNjF9G0m0gIIFQHC9q3cG92NwmhVAV3REMsM8B3tCgJSp2gLjGWS21YqFFclsoDQGVBcPvL9mD8HFlXHXQd5gx6UXAw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_e1726288819042908537dac6d230dbd7",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_discussion_replies(
    request: Request,
    db: Session,
):

    query = db.query(models.DiscussionReplies)

    discussion_replies_all = query.all()
    discussion_replies_all = (
        [new_data.to_dict() for new_data in discussion_replies_all]
        if discussion_replies_all
        else discussion_replies_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discussion_replies_all": discussion_replies_all},
    }
    return res


async def get_discussion_replies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiscussionReplies)
    query = query.filter(and_(models.DiscussionReplies.id == id))

    discussion_replies_one = query.first()

    discussion_replies_one = (
        (
            discussion_replies_one.to_dict()
            if hasattr(discussion_replies_one, "to_dict")
            else vars(discussion_replies_one)
        )
        if discussion_replies_one
        else discussion_replies_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discussion_replies_one": discussion_replies_one},
    }
    return res


async def post_discussion_replies(
    request: Request,
    db: Session,
    raw_data: schemas.PostDiscussionReplies,
):
    thread_id: Union[int, float] = raw_data.thread_id
    user_id: Union[int, float] = raw_data.user_id
    body: str = raw_data.body
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "user_id": user_id,
        "thread_id": thread_id,
        "created_at_dt": created_at_dt,
    }
    new_discussion_replies = models.DiscussionReplies(**record_to_be_added)
    db.add(new_discussion_replies)
    db.commit()
    db.refresh(new_discussion_replies)
    discussion_replies_inserted_record = new_discussion_replies.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "discussion_replies_inserted_record": discussion_replies_inserted_record
        },
    }
    return res


async def put_discussion_replies_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDiscussionRepliesId,
):
    id: str = raw_data.id
    thread_id: Union[int, float] = raw_data.thread_id
    user_id: Union[int, float] = raw_data.user_id
    body: str = raw_data.body
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DiscussionReplies)
    query = query.filter(and_(models.DiscussionReplies.id == id))
    discussion_replies_edited_record = query.first()

    if discussion_replies_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "user_id": user_id,
            "thread_id": thread_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(discussion_replies_edited_record, key, value)

        db.commit()

        db.refresh(discussion_replies_edited_record)

        discussion_replies_edited_record = (
            discussion_replies_edited_record.to_dict()
            if hasattr(discussion_replies_edited_record, "to_dict")
            else vars(discussion_replies_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discussion_replies_edited_record": discussion_replies_edited_record},
    }
    return res


async def get_study_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.StudySessions)

    study_sessions_all = query.all()
    study_sessions_all = (
        [new_data.to_dict() for new_data in study_sessions_all]
        if study_sessions_all
        else study_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_all": study_sessions_all},
    }
    return res


async def get_study_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))

    study_sessions_one = query.first()

    study_sessions_one = (
        (
            study_sessions_one.to_dict()
            if hasattr(study_sessions_one, "to_dict")
            else vars(study_sessions_one)
        )
        if study_sessions_one
        else study_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_one": study_sessions_one},
    }
    return res


async def post_study_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudySessions,
):
    group_id: Union[int, float] = raw_data.group_id
    created_by: Union[int, float] = raw_data.created_by
    title: str = raw_data.title
    description: str = raw_data.description
    proposed_times: str = convert_to_datetime(raw_data.proposed_times)
    confirmed_time_dt: str = convert_to_datetime(raw_data.confirmed_time_dt)
    location_or_link: str = raw_data.location_or_link
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "group_id": group_id,
        "created_by": created_by,
        "description": description,
        "created_at_dt": created_at_dt,
        "proposed_times": proposed_times,
        "location_or_link": location_or_link,
        "confirmed_time_dt": confirmed_time_dt,
    }
    new_study_sessions = models.StudySessions(**record_to_be_added)
    db.add(new_study_sessions)
    db.commit()
    db.refresh(new_study_sessions)
    study_sessions_inserted_record = new_study_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_inserted_record": study_sessions_inserted_record},
    }
    return res


async def put_study_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudySessionsId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    created_by: Union[int, float] = raw_data.created_by
    title: str = raw_data.title
    description: str = raw_data.description
    proposed_times: str = convert_to_datetime(raw_data.proposed_times)
    confirmed_time_dt: str = convert_to_datetime(raw_data.confirmed_time_dt)
    location_or_link: str = raw_data.location_or_link
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))
    study_sessions_edited_record = query.first()

    if study_sessions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "group_id": group_id,
            "created_by": created_by,
            "description": description,
            "created_at_dt": created_at_dt,
            "proposed_times": proposed_times,
            "location_or_link": location_or_link,
            "confirmed_time_dt": confirmed_time_dt,
        }.items():
            setattr(study_sessions_edited_record, key, value)

        db.commit()

        db.refresh(study_sessions_edited_record)

        study_sessions_edited_record = (
            study_sessions_edited_record.to_dict()
            if hasattr(study_sessions_edited_record, "to_dict")
            else vars(study_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_edited_record": study_sessions_edited_record},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """4C8NlQs1ItXo00KvG28t2AqYOCPVb7EEGhzY1whmKYE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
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


async def get_resources(
    request: Request,
    db: Session,
):

    query = db.query(models.Resources)

    resources_all = query.all()
    resources_all = (
        [new_data.to_dict() for new_data in resources_all]
        if resources_all
        else resources_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resources_all": resources_all},
    }
    return res


async def get_resources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Resources)
    query = query.filter(and_(models.Resources.id == id))

    resources_one = query.first()

    resources_one = (
        (
            resources_one.to_dict()
            if hasattr(resources_one, "to_dict")
            else vars(resources_one)
        )
        if resources_one
        else resources_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resources_one": resources_one},
    }
    return res


async def post_resources(
    request: Request,
    db: Session,
    raw_data: schemas.PostResources,
):
    group_id: Union[int, float] = raw_data.group_id
    uploaded_by: Union[int, float] = raw_data.uploaded_by
    title: str = raw_data.title
    description: str = raw_data.description
    file_url: str = raw_data.file_url
    file_type: str = raw_data.file_type
    topic_tag: str = raw_data.topic_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "file_url": file_url,
        "group_id": group_id,
        "file_type": file_type,
        "topic_tag": topic_tag,
        "description": description,
        "uploaded_by": uploaded_by,
        "created_at_dt": created_at_dt,
    }
    new_resources = models.Resources(**record_to_be_added)
    db.add(new_resources)
    db.commit()
    db.refresh(new_resources)
    resources_inserted_record = new_resources.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resources_inserted_record": resources_inserted_record},
    }
    return res


async def put_resources_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutResourcesId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    uploaded_by: Union[int, float] = raw_data.uploaded_by
    title: str = raw_data.title
    description: str = raw_data.description
    file_url: str = raw_data.file_url
    file_type: str = raw_data.file_type
    topic_tag: str = raw_data.topic_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Resources)
    query = query.filter(and_(models.Resources.id == id))
    resources_edited_record = query.first()

    if resources_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "file_url": file_url,
            "group_id": group_id,
            "file_type": file_type,
            "topic_tag": topic_tag,
            "description": description,
            "uploaded_by": uploaded_by,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(resources_edited_record, key, value)

        db.commit()

        db.refresh(resources_edited_record)

        resources_edited_record = (
            resources_edited_record.to_dict()
            if hasattr(resources_edited_record, "to_dict")
            else vars(resources_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resources_edited_record": resources_edited_record},
    }
    return res


async def delete_resources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Resources)
    query = query.filter(and_(models.Resources.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        resources_deleted = record_to_delete.to_dict()
    else:
        resources_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"resources_deleted": resources_deleted},
    }
    return res


async def delete_discussion_replies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiscussionReplies)
    query = query.filter(and_(models.DiscussionReplies.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        discussion_replies_deleted = record_to_delete.to_dict()
    else:
        discussion_replies_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"discussion_replies_deleted": discussion_replies_deleted},
    }
    return res


async def delete_study_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_sessions_deleted = record_to_delete.to_dict()
    else:
        study_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_deleted": study_sessions_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """4C8NlQs1ItXo00KvG28t2AqYOCPVb7EEGhzY1whmKYE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """4C8NlQs1ItXo00KvG28t2AqYOCPVb7EEGhzY1whmKYE=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
