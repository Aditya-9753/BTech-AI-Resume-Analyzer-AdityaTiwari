from fastapi import APIRouter, Depends, HTTPException, Query
from services.auth_service import get_user_by_email
from services.resume_service import (
    get_user_resumes,
    count_user_resumes,
    get_resume_by_id,
    delete_resume,
    get_resume_analysis,
    update_resume_notes,
    search_resumes,
    get_resume_history
)
from utils.security import decode_access_token
from fastapi.security import OAuth2PasswordBearer
from config.logger import logger
from config.database import db_manager

router = APIRouter(prefix='/api/resume', tags=['resume'])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/auth/login')


async def get_current_user(token: str = Depends(oauth2_scheme)):
    """Extract and validate JWT token, return user."""
    try:
        payload = decode_access_token(token)
        if not payload or 'sub' not in payload:
            raise HTTPException(status_code=401, detail='Invalid auth token')
        user = await get_user_by_email(payload['sub'])
        if not user:
            raise HTTPException(status_code=401, detail='User not found')
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_current_user: {str(e)}")
        raise HTTPException(status_code=401, detail='Authentication failed')


@router.get('/list')
async def list_resumes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user=Depends(get_current_user)
):
    """Get user's resume list with pagination."""
    try:
        user_id = str(current_user.get('id') or current_user.get('_id'))
        resumes = await get_user_resumes(user_id, skip, limit)
        total = await count_user_resumes(user_id)
        
        return {
            'count': len(resumes),
            'total': total,
            'skip': skip,
            'limit': limit,
            'data': resumes
        }
    except Exception as e:
        logger.error(f"Error listing resumes: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to fetch resumes')


@router.get('/history')
async def get_analysis_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user=Depends(get_current_user)
):
    """Get user's analysis history with pagination."""
    try:
        user_id = str(current_user.get('id') or current_user.get('_id'))
        history = await get_resume_history(user_id)
        
        return {
            'count': len(history),
            'data': history[skip:skip + limit],
            'total': len(history)
        }
    except Exception as e:
        logger.error(f"Error getting analysis history: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to fetch history')


@router.get('/{resume_id}')
async def get_resume_details(
    resume_id: str,
    current_user=Depends(get_current_user)
):
    """Get detailed resume and analysis by ID."""
    try:
        user_id = str(current_user.get('id') or current_user.get('_id'))
        
        resume = await get_resume_by_id(resume_id)
        if not resume:
            raise HTTPException(status_code=404, detail='Resume not found')
        
        if resume.get('user_id') != user_id:
            raise HTTPException(status_code=403, detail='Unauthorized access')
        
        return {
            'id': resume.get('id'),
            'filename': resume.get('filename'),
            'mode': resume.get('mode'),
            'job_level': resume.get('job_level'),
            'analysis': resume.get('analysis'),
            'created_at': resume.get('created_at'),
            'user_notes': resume.get('user_notes', '')
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting resume details: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to fetch resume')


@router.delete('/{resume_id}')
async def delete_resume_record(
    resume_id: str,
    current_user=Depends(get_current_user)
):
    """Delete a resume record."""
    try:
        user_id = str(current_user.get('id') or current_user.get('_id'))
        
        success = await delete_resume(resume_id, user_id)
        if not success:
            raise HTTPException(status_code=404, detail='Resume not found or unauthorized')
        
        return {'message': 'Resume deleted successfully'}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting resume: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to delete resume')


@router.post('/{resume_id}/notes')
async def save_resume_notes(
    resume_id: str,
    notes: str,
    current_user=Depends(get_current_user)
):
    """Save notes for a resume."""
    try:
        user_id = str(current_user.get('id') or current_user.get('_id'))
        
        success = await update_resume_notes(resume_id, user_id, notes)
        if not success:
            raise HTTPException(status_code=404, detail='Resume not found')
        
        return {'message': 'Notes saved successfully'}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving notes: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to save notes')


@router.get('/search/{query}')
async def search_user_resumes(
    query: str,
    current_user=Depends(get_current_user)
):
    """Search resumes by filename, mode, or job level."""
    try:
        if not query or len(query) < 2:
            raise HTTPException(status_code=400, detail='Query must be at least 2 characters')
        
        user_id = str(current_user.get('id') or current_user.get('_id'))
        results = await search_resumes(user_id, query)
        
        return {
            'query': query,
            'count': len(results),
            'results': results
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching resumes: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to search resumes')
