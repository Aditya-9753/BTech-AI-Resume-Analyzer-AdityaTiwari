from datetime import datetime
from typing import Optional, List, Dict, Any
from config.database import db_manager
from config.logger import logger
from bson import ObjectId
from fastapi import HTTPException


# ✅ Safe DB getter
def get_db_safe():
    try:
        return db_manager.get_db()
    except Exception:
        return None


async def get_resume_by_id(resume_id: str) -> Optional[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return None

        resume = await db["resumes"].find_one({'_id': ObjectId(resume_id)})
        if resume:
            resume['id'] = str(resume['_id'])
        return resume

    except Exception as e:
        logger.error(f"Error getting resume: {str(e)}")
        return None


async def get_user_resumes(user_id: str, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return []

        cursor = db["resumes"].find({'user_id': user_id}) \
            .sort('created_at', -1) \
            .skip(skip) \
            .limit(limit)

        resumes = await cursor.to_list(length=limit)

        for resume in resumes:
            resume['id'] = str(resume.get('_id', ''))

        return resumes

    except Exception as e:
        logger.error(f"Error getting user resumes: {str(e)}")
        return []


async def count_user_resumes(user_id: str) -> int:
    try:
        db = get_db_safe()
        if not db:
            return 0

        return await db["resumes"].count_documents({'user_id': user_id})

    except Exception as e:
        logger.error(f"Error counting resumes: {str(e)}")
        return 0


async def delete_resume(resume_id: str, user_id: str) -> bool:
    try:
        db = get_db_safe()
        if not db:
            return False

        result = await db["resumes"].delete_one({
            '_id': ObjectId(resume_id),
            'user_id': user_id
        })

        if result.deleted_count == 0:
            logger.warning(f"Unauthorized delete: {resume_id}")
            return False

        logger.info(f"Resume deleted: {resume_id}")
        return True

    except Exception as e:
        logger.error(f"Error deleting resume: {str(e)}")
        return False


async def get_resume_analysis(resume_id: str) -> Optional[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return None

        resume = await db["resumes"].find_one(
            {'_id': ObjectId(resume_id)},
            {'analysis': 1}
        )

        return resume.get('analysis') if resume else None

    except Exception as e:
        logger.error(f"Error getting analysis: {str(e)}")
        return None


async def update_resume_notes(resume_id: str, user_id: str, notes: str) -> bool:
    try:
        db = get_db_safe()
        if not db:
            return False

        result = await db["resumes"].update_one(
            {'_id': ObjectId(resume_id), 'user_id': user_id},
            {'$set': {'user_notes': notes, 'updated_at': datetime.utcnow()}}
        )

        return result.modified_count > 0

    except Exception as e:
        logger.error(f"Error updating notes: {str(e)}")
        return False


async def search_resumes(user_id: str, query: str) -> List[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return []

        cursor = db["resumes"].find({
            'user_id': user_id,
            '$or': [
                {'filename': {'$regex': query, '$options': 'i'}},
                {'job_level': {'$regex': query, '$options': 'i'}},
                {'mode': {'$regex': query, '$options': 'i'}}
            ]
        }).sort('created_at', -1)

        resumes = await cursor.to_list(length=None)

        for resume in resumes:
            resume['id'] = str(resume.get('_id', ''))

        return resumes

    except Exception as e:
        logger.error(f"Error searching resumes: {str(e)}")
        return []


async def get_resume_history(user_id: str) -> List[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return []

        cursor = db["resumes"].find({'user_id': user_id}) \
            .sort('created_at', -1)

        resumes = await cursor.to_list(length=None)

        result = []
        for resume in resumes:
            analysis = resume.get('analysis', {})

            result.append({
                'id': str(resume.get('_id', '')),
                'filename': resume.get('filename', 'Unknown'),
                'mode': resume.get('mode', 'normal'),
                'job_level': resume.get('job_level'),
                'match_score': analysis.get('match_score', 0),
                'ats_score': analysis.get('ats_score', 0),
                'created_at': resume.get('created_at'),
                'selection_probability': analysis.get('selection_probability', 0)
            })

        return result

    except Exception as e:
        logger.error(f"Error getting history: {str(e)}")
        return []