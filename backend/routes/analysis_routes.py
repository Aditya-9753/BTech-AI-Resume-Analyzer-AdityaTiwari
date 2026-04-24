from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.security import OAuth2PasswordBearer
from typing import Optional, List
from services.analysis_service import run_analysis
from services.auth_service import get_user_by_email
from utils.security import decode_access_token
from config.database import db_manager
from config.logger import logger
from utils.file_parser import extract_text
from datetime import datetime

router = APIRouter(prefix='/api/analysis', tags=['analysis'])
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


@router.post('/run')
async def analyze_resume(
    mode: str = Form(...),
    job_level: Optional[str] = Form(None),
    file: UploadFile = File(...),
    domains: Optional[str] = Form(None),
    sub_types: Optional[str] = Form(None),
    goals: Optional[str] = Form(None),
    context_label: Optional[str] = Form(None),
    job_description: Optional[str] = Form(None),
    current_user=Depends(get_current_user),
):
    import json as _json

    def _safe_list(raw):
        if not raw:
            return []
        try:
            parsed = _json.loads(raw)
            return parsed if isinstance(parsed, list) else []
        except Exception:
            return []

    if mode not in ['normal', 'job-level']:
        raise HTTPException(status_code=400, detail='mode must be "normal" or "job-level"')
    if mode == 'job-level' and not job_level:
        raise HTTPException(status_code=400, detail='job_level required when mode is job-level')

    contents = await file.read()
    if len(contents) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail='File size exceeds 25 MB limit')

    allowed_types = {'.pdf', '.docx', '.doc'}
    file_ext = '.' + (file.filename.split('.')[-1].lower() if file.filename else '')
    if file_ext not in allowed_types:
        raise HTTPException(status_code=400, detail=f'Unsupported file type. Allowed: {", ".join(allowed_types)}')

    try:
        text = extract_text(contents, file.filename)
        if not text or len(text.strip()) < 50:
            raise HTTPException(status_code=400, detail='Could not extract meaningful text from file')
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Text extraction error: {str(e)}")
        raise HTTPException(status_code=500, detail='Error processing resume file')

    parsed_domains   = _safe_list(domains)
    parsed_sub_types = _safe_list(sub_types)
    parsed_goals     = _safe_list(goals)

    try:
        result = await run_analysis(
            user_id=str(current_user.id),
            filename=file.filename,
            content=text,
            mode=mode,
            job_level=job_level,
            job_description=job_description,
        )

        # Attach extra context so Gemini uses it
        result['domains']       = parsed_domains
        result['sub_types']     = parsed_sub_types
        result['goals']         = parsed_goals
        result['context_label'] = context_label or ''
        result['job_description_provided'] = bool(job_description)
        if job_description:
            result['job_description'] = job_description


    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail='Resume analysis failed. Please try again.')

    # Save to DB will be handled by caller or inside run_analysis as per instructions

    return {'success': True, 'data': result}


@router.get('/history')
async def get_history(
    limit: int = 50,
    skip: int = 0,
    current_user=Depends(get_current_user),
) -> List[dict]:
    """
    Get user's analysis history.
    
    Parameters:
    - limit: Max number of records (default: 50)
    - skip: Pagination offset (default: 0)
    
    Returns: List of previous analyses sorted by date (newest first)
    """
    try:
        if limit > 200 or limit < 1:
            limit = 50
        if skip < 0:
            skip = 0
        
        records = []
        cursor = (db_manager.db.resumes
                 .find({'user_id': str(current_user.id)})
                 .sort('created_at', -1)
                 .skip(skip)
                 .limit(limit))
        
        async for doc in cursor:
            records.append({
                'id': str(doc.get('_id')),
                'filename': doc.get('filename'),
                'mode': doc.get('mode'),
                'job_level': doc.get('job_level'),
                'match_score': doc.get('analysis', {}).get('match_score'),
                'ats_score': doc.get('analysis', {}).get('ats_score'),
                'created_at': doc.get('created_at'),
            })
        
        logger.info(f"Retrieved {len(records)} history records for user {current_user.id}")
        return records
        
    except Exception as e:
        logger.error(f"Error in get_history: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve history')


@router.get('/detail/{analysis_id}')
async def get_analysis_detail(
    analysis_id: str,
    current_user=Depends(get_current_user),
):
    """
    Get detailed analysis result by ID.
    
    Returns: Full analysis with graph data, suggestions, and all metrics
    """
    try:
        from bson import ObjectId
        
        if not ObjectId.is_valid(analysis_id):
            raise HTTPException(status_code=400, detail='Invalid analysis ID')
        
        doc = await db_manager.db.resumes.find_one({
            '_id': ObjectId(analysis_id),
            'user_id': str(current_user.id),
        })
        
        if not doc:
            raise HTTPException(status_code=404, detail='Analysis not found')
        
        return {
            'id': str(doc.get('_id')),
            'filename': doc.get('filename'),
            'mode': doc.get('mode'),
            'job_level': doc.get('job_level'),
            'analysis': doc.get('analysis'),
            'created_at': doc.get('created_at'),
        }
        
    except Exception as e:
        logger.error(f"Error in get_analysis_detail: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve analysis details')

@router.get('/user-dashboard')
async def get_user_dashboard(current_user=Depends(get_current_user)):
    """
    Get aggregated user dashboard data (score trends, section scores, recent history, insights).
    """
    try:
        # Fetch up to 10 most recent resumes for trend calculation
        cursor = (db_manager.db.resumes
                 .find({'user_id': str(current_user.id)})
                 .sort('created_at', -1)
                 .limit(10))
                 
        history = []
        async for doc in cursor:
            history.append(doc)
            
        history.reverse() # Oldest to newest for the trend chart
        
        if not history:
            return {
                "message": "No resumes found",
                "score_trend": [],
                "latest_section_scores": [],
                "recent_history": [],
                "insights": ["Upload your first resume to see your personalized dashboard!"],
                "stats": {"total_resumes": 0, "avg_score": 0}
            }

        # Calculate Stats
        total_resumes = len(history)
        avg_score = sum(doc.get('analysis', {}).get('match_score', 0) for doc in history) / total_resumes
        
        # Build Score Trend (LineChart)
        score_trend = []
        for doc in history:
            dt = doc.get('created_at')
            date_str = dt.strftime('%b %d') if dt else 'Unknown'
            # Prevent duplicate dates in graph by checking last entry or appending time
            score_trend.append({
                "date": date_str,
                "score": doc.get('analysis', {}).get('match_score', 0)
            })

        # Get Latest Section Scores (BarChart)
        latest_resume = history[-1]
        latest_analysis = latest_resume.get('analysis', {})
        section_scores_dict = latest_analysis.get('section_scores', {})
        
        # Ensure fallback format for Recharts
        latest_section_scores = [
            {"name": "Skills", "value": section_scores_dict.get("skills", 0)},
            {"name": "Experience", "value": section_scores_dict.get("experience", 0)},
            {"name": "Projects", "value": section_scores_dict.get("projects", 0)},
            {"name": "Education", "value": section_scores_dict.get("education", 0)}
        ]

        # Smart Insights Logic
        insights = []
        
        # Trend Insight
        if len(history) >= 2:
            prev_score = history[-2].get('analysis', {}).get('match_score', 0)
            curr_score = latest_analysis.get('match_score', 0)
            diff = curr_score - prev_score
            if diff > 0:
                insights.append({"type": "positive", "text": f"Your resume score improved by {round(diff, 1)}% from your previous upload!"})
            elif diff < 0:
                insights.append({"type": "negative", "text": f"Your resume score dropped by {round(abs(diff), 1)}%. Consider adding more targeted keywords."})
            else:
                insights.append({"type": "neutral", "text": "Your resume score remained the same. Try adding new quantifiable achievements."})
        
        # Strongest/Weakest Section Insight
        if latest_section_scores:
            strongest = max(latest_section_scores, key=lambda x: x['value'])
            weakest = min(latest_section_scores, key=lambda x: x['value'])
            
            insights.append({"type": "positive", "text": f"Your strongest section is {strongest['name']} ({round(strongest['value'])}%)."})
            
            if weakest['value'] < 60:
                insights.append({"type": "negative", "text": f"You need improvement in {weakest['name']}. Focus on upgrading this section."})

        # Recent history for table
        recent_history = []
        for doc in reversed(history[-5:]): # latest 5
            recent_history.append({
                "id": str(doc.get('_id')),
                "filename": doc.get('filename'),
                "score": doc.get('analysis', {}).get('match_score', 0),
                "date": doc.get('created_at').strftime('%Y-%m-%d') if doc.get('created_at') else "Unknown"
            })

        return {
            "score_trend": score_trend,
            "latest_section_scores": latest_section_scores,
            "recent_history": recent_history,
            "insights": insights,
            "stats": {
                "total_resumes": total_resumes,
                "avg_score": round(avg_score, 1)
            }
        }
        
    except Exception as e:
        logger.error(f"Error in user dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve dashboard data')

@router.get('/score-comparison/{analysis_id}')
async def get_score_comparison(
    analysis_id: str,
    current_user=Depends(get_current_user)
):
    try:
        from bson import ObjectId
        if not ObjectId.is_valid(analysis_id):
            raise HTTPException(status_code=400, detail='Invalid analysis ID')
        
        # Fetch current analysis
        current = await db_manager.db.resumes.find_one({
            '_id': ObjectId(analysis_id),
            'user_id': str(current_user.id)
        })
        
        if not current:
            raise HTTPException(status_code=404, detail='Analysis not found')
            
        # Fetch previous analysis (latest one before this one's created_at, for same user)
        previous = await db_manager.db.resumes.find_one(
            {
                'user_id': str(current_user.id),
                'created_at': {'$lt': current.get('created_at')}
            },
            sort=[('created_at', -1)]
        )
        
        if not previous:
            return {"first_time": True}
            
        c_analysis = current.get('analysis', {})
        p_analysis = previous.get('analysis', {})
        
        c_match = c_analysis.get('match_score', 0)
        p_match = p_analysis.get('match_score', 0)
        c_ats = c_analysis.get('ats_score', 0)
        p_ats = p_analysis.get('ats_score', 0)
        
        c_sections = c_analysis.get('section_scores', {})
        p_sections = p_analysis.get('section_scores', {})
        
        section_diffs = {}
        for sec in ['skills', 'experience', 'projects', 'education']:
            section_diffs[sec] = c_sections.get(sec, 0) - p_sections.get(sec, 0)
            
        biggest_drop = min(section_diffs, key=section_diffs.get) if section_diffs else "none"
        most_improved = max(section_diffs, key=section_diffs.get) if section_diffs else "none"
        
        match_diff = c_match - p_match
        
        verdict = "Great improvement! Your resume is significantly stronger." if match_diff > 5 else \
                 "Slight improvement. Keep adding targeted keywords!" if match_diff > 0 else \
                 "Scores have dropped. Consider reviewing the latest changes." if match_diff < 0 else \
                 "Scores are the same. Try adding specific quantifiable results."
                 
        return {
            "first_time": False,
            "current": {
                "id": str(current.get('_id')),
                "match_score": c_match,
                "ats_score": c_ats,
                "section_scores": c_sections,
                "created_at": current.get('created_at').isoformat() if current.get('created_at') else None
            },
            "previous": {
                "id": str(previous.get('_id')),
                "match_score": p_match,
                "ats_score": p_ats,
                "section_scores": p_sections,
                "created_at": previous.get('created_at').isoformat() if previous.get('created_at') else None
            },
            "improvements": {
                "match_score_diff": match_diff,
                "ats_score_diff": c_ats - p_ats,
                "section_diffs": section_diffs,
                "most_improved_section": most_improved,
                "biggest_drop_section": biggest_drop,
                "overall_verdict": verdict
            }
        }
    except Exception as e:
        logger.error(f"Error in score comparison: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to compare scores')

