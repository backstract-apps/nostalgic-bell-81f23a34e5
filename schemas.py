from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DiscussionReplies(BaseModel):
    thread_id: int
    user_id: int
    body: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadDiscussionReplies(BaseModel):
    thread_id: int
    user_id: int
    body: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DiscussionThreads(BaseModel):
    group_id: int
    created_by: int
    title: str
    body: Optional[str]=None
    topic_tag: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDiscussionThreads(BaseModel):
    group_id: int
    created_by: int
    title: str
    body: Optional[str]=None
    topic_tag: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GroupMemberships(BaseModel):
    user_id: int
    group_id: int
    role: Optional[str]=None
    joined_at_dt: Optional[Any]=None
    sessions_attended: Optional[Union[int, float]]=None
    resources_contributed: Optional[Union[int, float]]=None
    discussion_posts_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadGroupMemberships(BaseModel):
    user_id: int
    group_id: int
    role: Optional[str]=None
    joined_at_dt: Optional[Any]=None
    sessions_attended: Optional[Union[int, float]]=None
    resources_contributed: Optional[Union[int, float]]=None
    discussion_posts_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    notification_type: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    notification_type: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    courses: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    courses: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Resources(BaseModel):
    group_id: int
    uploaded_by: int
    title: str
    description: Optional[str]=None
    file_url: Optional[str]=None
    file_type: Optional[str]=None
    topic_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadResources(BaseModel):
    group_id: int
    uploaded_by: int
    title: str
    description: Optional[str]=None
    file_url: Optional[str]=None
    file_type: Optional[str]=None
    topic_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudyGroups(BaseModel):
    name: str
    description: Optional[str]=None
    subject_category: Optional[str]=None
    privacy: Optional[str]=None
    invite_code: Optional[str]=None
    is_archived: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStudyGroups(BaseModel):
    name: str
    description: Optional[str]=None
    subject_category: Optional[str]=None
    privacy: Optional[str]=None
    invite_code: Optional[str]=None
    is_archived: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudySessions(BaseModel):
    group_id: int
    created_by: int
    title: str
    description: Optional[str]=None
    proposed_times: Optional[str]=None
    confirmed_time_dt: Optional[Any]=None
    location_or_link: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStudySessions(BaseModel):
    group_id: int
    created_by: int
    title: str
    description: Optional[str]=None
    proposed_times: Optional[str]=None
    confirmed_time_dt: Optional[Any]=None
    location_or_link: Optional[str]=None
    status: Optional[str]=None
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




class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    courses: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    courses: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGroupMemberships(BaseModel):
    user_id: Union[int, float] = Field(...)
    group_id: Union[int, float] = Field(...)
    role: Optional[str]=None
    joined_at_dt: Optional[str]=None
    sessions_attended: Optional[Union[int, float]]=None
    resources_contributed: Optional[Union[int, float]]=None
    discussion_posts_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyGroups(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    subject_category: Optional[str]=None
    privacy: Optional[str]=None
    invite_code: Optional[str]=None
    is_archived: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyGroupsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    subject_category: Optional[str]=None
    privacy: Optional[str]=None
    invite_code: Optional[str]=None
    is_archived: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGroupMembershipsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    group_id: Union[int, float] = Field(...)
    role: Optional[str]=None
    joined_at_dt: Optional[str]=None
    sessions_attended: Optional[Union[int, float]]=None
    resources_contributed: Optional[Union[int, float]]=None
    discussion_posts_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDiscussionThreads(BaseModel):
    group_id: Union[int, float] = Field(...)
    created_by: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    topic_tag: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDiscussionThreadsId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    created_by: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    topic_tag: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDiscussionReplies(BaseModel):
    thread_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    body: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDiscussionRepliesId(BaseModel):
    id: str = Field(..., max_length=100)
    thread_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    body: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudySessions(BaseModel):
    group_id: Union[int, float] = Field(...)
    created_by: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    proposed_times: Optional[str]=None
    confirmed_time_dt: Optional[str]=None
    location_or_link: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudySessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    created_by: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    proposed_times: Optional[str]=None
    confirmed_time_dt: Optional[str]=None
    location_or_link: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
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



class PostResources(BaseModel):
    group_id: Union[int, float] = Field(...)
    uploaded_by: Union[int, float] = Field(...)
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    file_url: Optional[str]=None
    file_type: Optional[str]=None
    topic_tag: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutResourcesId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    uploaded_by: Union[int, float] = Field(...)
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    file_url: Optional[str]=None
    file_type: Optional[str]=None
    topic_tag: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGroupMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for get_group_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyGroupsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGroupMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_group_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDiscussionThreadsIdQueryParams(BaseModel):
    """Query parameter validation for get_discussion_threads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyGroupsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDiscussionThreadsIdQueryParams(BaseModel):
    """Query parameter validation for delete_discussion_threads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDiscussionRepliesIdQueryParams(BaseModel):
    """Query parameter validation for get_discussion_replies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudySessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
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


class GetResourcesIdQueryParams(BaseModel):
    """Query parameter validation for get_resources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteResourcesIdQueryParams(BaseModel):
    """Query parameter validation for delete_resources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDiscussionRepliesIdQueryParams(BaseModel):
    """Query parameter validation for delete_discussion_replies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudySessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
