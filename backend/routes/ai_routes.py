from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.security import OAuth2PasswordBearer
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from bson import ObjectId
from config.logger import logger
from config.database import db_manager
from utils.security import decode_access_token
from services.auth_service import get_user_by_email
from services.gemini_service import generate_ai_feedback
from services.bulk_ranking_service import rank_resumes

router = APIRouter(prefix='/api/ai', tags=['ai'])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/auth/login')


class AIRequest(BaseModel):
    analysis_id: Optional[str] = None
    resume_text: Optional[str] = None
    analysis: Optional[Dict[str, Any]] = None


async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        logger.info(f"Checking token in ai_routes: {token[:10]}...")
        payload = decode_access_token(token)
        if not payload or 'sub' not in payload:
            logger.error("Token decoding failed or no sub in payload")
            raise HTTPException(status_code=401, detail='Invalid auth token')
        user = await get_user_by_email(payload['sub'])
        if not user:
            logger.error("User not found in DB")
            raise HTTPException(status_code=401, detail='User not found')
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f'Error in get_current_user: {str(e)}')
        raise HTTPException(status_code=401, detail='Authentication failed')


@router.post('/feedback')
async def ai_feedback(request: AIRequest, current_user=Depends(get_current_user)):
    try:
        if request.analysis_id:
            if not ObjectId.is_valid(request.analysis_id):
                raise HTTPException(status_code=400, detail='Invalid analysis ID')

            doc = await db_manager.db.resumes.find_one({
                '_id': ObjectId(request.analysis_id),
                'user_id': str(current_user.id),
            })
            if not doc:
                raise HTTPException(status_code=404, detail='Analysis not found')

            resume_text = doc.get('raw_text') or doc.get('extracted_text') or ''
            analysis = doc.get('analysis', {})
        else:
            resume_text = request.resume_text or ''
            analysis = request.analysis or {}

        if not resume_text or not analysis:
            raise HTTPException(status_code=400, detail='Resume text and analysis data are required for AI feedback')

        feedback = await generate_ai_feedback(resume_text, analysis)
        
        from datetime import datetime
        # Track AI feedback invocation if analysis_id is present
        if request.analysis_id:
            user_name = current_user.full_name or "User"
            await db_manager.db.resumes.update_one(
                {'_id': ObjectId(request.analysis_id)},
                {
                   '$push': {
                       'ai_feedbacks': {
                           'generated_at': datetime.utcnow(),
                           'generated_by': user_name,
                           'user_id': str(current_user.id)
                        }
                   },
                   '$set': {
                       'last_ai_feedback_time': datetime.utcnow()
                   }
                }
            )
            
        return {'success': True, 'data': feedback, 'timestamp': str(datetime.utcnow())}
    except HTTPException:
        raise
    except ValueError as exc:
        logger.error(f'AI feedback validation: {str(exc)}')
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        error_msg = str(exc)
        logger.error(f'AI feedback error: {error_msg}')
        if '429' in error_msg or 'quota' in error_msg.lower() or 'rate' in error_msg.lower():
            raise HTTPException(status_code=429, detail='AI service is temporarily busy. Please wait 30 seconds and try again.')
        raise HTTPException(status_code=500, detail='AI feedback generation failed. Please try again in a moment.')


@router.post('/bulk-rank')
async def bulk_rank(
    job_description: str = Form(...),
    files: List[UploadFile] = File(...),
    current_user=Depends(get_current_user),
):
    try:
        if not job_description.strip():
            raise HTTPException(status_code=400, detail='Job description is required')

        if len(files) > 50:
            raise HTTPException(status_code=400, detail='Maximum 50 resumes allowed')

        candidates = []
        for file in files:
            contents = await file.read()
            if len(contents) > 25 * 1024 * 1024:
                raise HTTPException(status_code=413, detail=f'File {file.filename} exceeds size limit')

            try:
                from utils.file_parser import extract_text
                text = extract_text(contents, file.filename)
            except Exception as exc:
                logger.error(f'File parsing error for {file.filename}: {str(exc)}')
                raise HTTPException(status_code=400, detail=f'Could not parse file {file.filename}')

            candidates.append({'filename': file.filename, 'text': text})

        ranked = await rank_resumes(job_description, candidates)
        return {'success': True, 'data': {'job_description': job_description, 'ranked_candidates': ranked}, 'timestamp': str(__import__('datetime').datetime.utcnow())}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f'Bulk rank error: {str(exc)}')
        raise HTTPException(status_code=500, detail='Bulk ranking failed')

@router.post('/rewrite')
async def rewrite_resume(
    request: AIRequest,
    current_user=Depends(get_current_user)
):
    try:
        from services.gemini_service import generate_resume_rewriter
        from datetime import datetime
        
        if not request.analysis_id or not ObjectId.is_valid(request.analysis_id):
            raise HTTPException(status_code=400, detail='Invalid analysis ID')
            
        doc = await db_manager.db.resumes.find_one({
            '_id': ObjectId(request.analysis_id),
            'user_id': str(current_user.id),
        })
        if not doc:
            raise HTTPException(status_code=404, detail='Analysis not found')
            
        resume_text = doc.get('raw_text') or doc.get('extracted_text') or ''
        analysis = doc.get('analysis', {})
        
        result = await generate_resume_rewriter(resume_text, analysis)
        
        user_name = current_user.full_name or "User"
        # Track usage
        await db_manager.db.resumes.update_one(
            {'_id': ObjectId(request.analysis_id)},
            {
               '$push': {
                   'ai_feedbacks': {
                       'generated_at': datetime.utcnow(),
                       'generated_by': user_name,
                       'user_id': str(current_user.id),
                       'type': 'rewrite'
                    }
               }
            }
        )
        
        return {"success": True, "data": result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in rewrite_resume: {str(e)}")
        if '429' in str(e):
            raise HTTPException(status_code=429, detail='Rate limit hit. Try again.')
        raise HTTPException(status_code=500, detail='Failed to generate rewrites')

@router.post('/job-insights')
async def get_job_insights(
    request: AIRequest,
    current_user=Depends(get_current_user)
):
    try:
        from services.gemini_service import generate_job_market_insights
        from datetime import datetime
        
        if not request.analysis_id or not ObjectId.is_valid(request.analysis_id):
            raise HTTPException(status_code=400, detail='Invalid analysis ID')
            
        doc = await db_manager.db.resumes.find_one({
            '_id': ObjectId(request.analysis_id),
            'user_id': str(current_user.id),
        })
        if not doc:
            raise HTTPException(status_code=404, detail='Analysis not found')
            
        analysis = doc.get('analysis', {})
        
        result = await generate_job_market_insights(analysis)
        
        user_name = current_user.full_name or "User"
        # Track usage
        await db_manager.db.resumes.update_one(
            {'_id': ObjectId(request.analysis_id)},
            {
               '$push': {
                   'job_insights': {
                       'generated_at': datetime.utcnow(),
                       'generated_by': user_name,
                       'user_id': str(current_user.id)
                    }
               }
            }
        )
        
        return {"success": True, "data": result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_job_insights: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to generate job market insights')
