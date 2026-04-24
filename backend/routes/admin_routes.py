from fastapi import APIRouter, Depends, HTTPException
from middleware.auth_dependencies import require_role
from config.database import db_manager
from config.logger import logger
from analytics.stats_service import get_stats_summary, get_skill_gap_data, get_score_distribution
from analytics.charts_data import get_resume_uploads_chart_data, get_match_score_distribution, get_ai_feedback_usage_by_user
from datetime import datetime, timedelta
from bson import ObjectId

router = APIRouter(prefix='/api/admin', tags=['admin'])

@router.get('/ai-feedback-usage')
async def get_ai_feedback_usage(current_user=Depends(require_role('admin'))):
    try:
        logger.info(f"Admin ai feedback usage request by {current_user.email}")
        db = db_manager.get_db()
        if db is None:
            return {'data': [], 'message': 'Database not connected'}
        
        usage = await get_ai_feedback_usage_by_user()
        return {'data': usage}
    except Exception as e:
        logger.error(f"Error in get_ai_feedback_usage: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve AI feedback usage')

def serialize_mongo(obj):
    if isinstance(obj, ObjectId):
        return str(obj)
    if isinstance(obj, dict):
        return {k: serialize_mongo(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [serialize_mongo(item) for item in obj]
    return obj


# ================= COMPREHENSIVE DASHBOARD ENDPOINT =================
@router.get('/dashboard')
async def get_dashboard_data(current_user=Depends(require_role('admin'))):
    """
    Complete admin dashboard endpoint with all metrics.
    Uses MongoDB aggregation for efficient data retrieval.
    """
    try:
        logger.info(f"Admin dashboard request by {current_user.email}")

        db = db_manager.get_db()
        if db is None:
            logger.error("Database not connected - returning offline dashboard")
            return {
                "summary": {
                    "total_users": 0,
                    "total_resumes": 0,
                    "avg_score": 0.0,
                    "total_analyses": 0
                },
                "recent_resumes": [],
                "status_distribution": [],
                "job_level_distribution": [],
                "message": "Database not connected. Please ensure MongoDB is running."
            }
        
        # 🔥 MONGO AGGREGATION: Total Users
        total_users_result = await db["users"].aggregate([
            {
                "$count": "total"
            }
        ]).to_list(None)
        total_users = total_users_result[0]['total'] if total_users_result else 0
        
        # 🔥 MONGO AGGREGATION: Total Resumes
        total_resumes_result = await db["resumes"].aggregate([
            {
                "$count": "total"
            }
        ]).to_list(None)
        total_resumes = total_resumes_result[0]['total'] if total_resumes_result else 0
        
        # 🔥 MONGO AGGREGATION: Total AI Feedbacks
        ai_feedbacks_result = await db["resumes"].aggregate([
            { "$match": { "ai_feedbacks": { "$exists": True, "$type": "array" } } },
            { "$project": { "count": { "$size": "$ai_feedbacks" } } },
            { "$group": { "_id": None, "total": { "$sum": "$count" } } }
        ]).to_list(None)
        total_ai_feedbacks = ai_feedbacks_result[0]['total'] if ai_feedbacks_result else 0
        
        # 🔥 MONGO AGGREGATION: Average Resume Score
        avg_score_result = await db["resumes"].aggregate([
            {
                "$group": {
                    "_id": None,
                    "avg_score": {
                        "$avg": "$analysis.match_score"
                    }
                }
            }
        ]).to_list(None)
        avg_score = round(avg_score_result[0]['avg_score'], 2) if avg_score_result and avg_score_result[0].get('avg_score') else 0
        
        # 🔥 MONGO AGGREGATION: Recent Resumes (Last 5)
        recent_resumes = await db["resumes"].aggregate([
            {
                "$sort": {
                    "created_at": -1
                }
            },
            {
                "$limit": 5
            },
            {
                "$project": {
                    "id": "$_id",
                    "filename": 1,
                    "user_id": 1,
                    "match_score": "$analysis.match_score",
                    "ats_score": "$analysis.ats_score",
                    "upload_timestamp": "$created_at",
                    "created_at": 1,
                    "job_level": 1,
                    "last_pdf_downloaded_by": 1,
                    "last_pdf_download_time": 1
                }
            }
        ]).to_list(None)
        
        # Convert ObjectId to string for JSON serialization
        recent_resumes_formatted = serialize_mongo(recent_resumes)
        
        # 🔥 MONGO AGGREGATION: Resume Status Distribution
        status_dist = await db["resumes"].aggregate([
            {
                "$group": {
                    "_id": "$processing_status",
                    "count": {
                        "$sum": 1
                    }
                }
            },
            {
                "$sort": {
                    "count": -1
                }
            }
        ]).to_list(None)
        
        # 🔥 MONGO AGGREGATION: Top Job Levels
        top_job_levels = await db["resumes"].aggregate([
            {
                "$match": {
                    "job_level": {
                        "$ne": None
                    }
                }
            },
            {
                "$group": {
                    "_id": "$job_level",
                    "count": {
                        "$sum": 1
                    }
                }
            },
            {
                "$sort": {
                    "count": -1
                }
            },
            {
                "$limit": 10
            }
        ]).to_list(None)
        
        return {
            "success": True,
            "data": serialize_mongo({
                "summary": {
                    "total_users": total_users,
                    "total_resumes": total_resumes,
                    "average_score": avg_score,
                    "total_ai_feedbacks": total_ai_feedbacks
                },
                "recent_resumes": recent_resumes_formatted,
                "status_distribution": status_dist,
                "job_level_distribution": top_job_levels,
                "timestamp": datetime.utcnow().isoformat()
            })
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_dashboard_data: {str(e)}")
        raise HTTPException(status_code=500, detail=f'Failed to retrieve dashboard data: {str(e)}')
@router.get('/stats')
async def get_stats(current_user=Depends(require_role('admin'))):
    try:
        logger.info(f"Admin stats request by {current_user.email}")
        stats = await get_stats_summary()
        return stats

    except Exception as e:
        logger.error(f"Error in get_stats: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve statistics')


# ================= SKILL GAPS =================
@router.get('/skill-gaps')
async def get_skill_gaps(
    top_n: int = 10,
    current_user=Depends(require_role('admin')),
):
    try:
        if top_n < 1 or top_n > 50:
            top_n = 10

        logger.info(f"Admin skill gaps request by {current_user.email}: top_n={top_n}")

        db = db_manager.get_db()
        if db is None:
            logger.error("Database not connected - returning empty skill gaps")
            return {
                'top_n': top_n,
                'data': [],
                'count': 0,
                'message': 'Database not connected'
            }

        skills = await get_skill_gap_data(top_n)

        return {
            'top_n': top_n,
            'data': skills,
            'count': len(skills),
        }

    except Exception as e:
        logger.error(f"Error in get_skill_gaps: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve skill gap data')


# ================= SCORE DISTRIBUTION =================
@router.get('/score-distribution')
async def get_score_distribution_data(current_user=Depends(require_role('admin'))):
    try:
        logger.info(f"Admin score distribution request by {current_user.email}")

        db = db_manager.get_db()
        if db is None:
            logger.error("Database not connected - returning empty score distribution")
            return {
                'data': [],
                'total': 0,
                'message': 'Database not connected'
            }

        distribution = await get_score_distribution()

        return {
            'data': distribution,
            'total': sum(item.get('count', 0) for item in distribution),
        }

    except Exception as e:
        logger.error(f"Error in get_score_distribution_data: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve score distribution')


# ================= UPLOAD CHART =================
@router.get('/uploads-chart')
async def get_uploads_chart(
    days: int = 30,
    current_user=Depends(require_role('admin')),
):
    try:
        if days < 1 or days > 365:
            days = 30

        logger.info(f"Admin uploads chart request by {current_user.email}: days={days}")

        db = db_manager.get_db()
        if db is None:
            logger.error("Database not connected - returning empty uploads chart")
            return {
                'days': days,
                'data': [],
                'message': 'Database not connected'
            }

        chart_data = await get_resume_uploads_chart_data(days)

        return {
            'days': days,
            'data': chart_data,
        }

    except Exception as e:
        logger.error(f"Error in get_uploads_chart: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve chart data')


# ================= MATCH SCORE DISTRIBUTION =================
@router.get('/match-score-distribution')
async def get_match_score_data(current_user=Depends(require_role('admin'))):
    try:
        logger.info(f"Admin match score distribution request by {current_user.email}")

        db = db_manager.get_db()
        if db is None:
            logger.error("Database not connected - returning empty match score distribution")
            return {
                'data': [],
                'total': 0,
                'message': 'Database not connected'
            }

        distribution = await get_match_score_distribution()

        return {
            'data': distribution,
            'total': sum(item.get('count', 0) for item in distribution),
        }

    except Exception as e:
        logger.error(f"Error in get_match_score_data: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve match score distribution')


# ================= RECENT ANALYSES =================
@router.get('/recent-analyses')
async def get_recent_analyses(
    limit: int = 20,
    current_user=Depends(require_role('admin')),
):
    try:
        if limit < 1 or limit > 100:
            limit = 20

        logger.info(f"Admin recent analyses request by {current_user.email}: limit={limit}")

        records = []
        cursor = (
            db_manager.db.resumes
            .find({})
            .sort('created_at', -1)
            .limit(limit)
        )

        async for doc in cursor:
            records.append({
                'id': str(doc.get('_id')),
                'filename': doc.get('filename'),
                'user_id': doc.get('user_id'),
                'mode': doc.get('mode'),
                'job_level': doc.get('job_level'),
                'match_score': doc.get('analysis', {}).get('match_score'),
                'ats_score': doc.get('analysis', {}).get('ats_score'),
                'created_at': doc.get('created_at'),
                'analysis': doc.get('analysis', {}),
                'last_pdf_downloaded_by': doc.get('last_pdf_downloaded_by'),
                'last_pdf_download_time': doc.get('last_pdf_download_time'),
                'last_ai_feedback_time': doc.get('last_ai_feedback_time'),
                'ai_feedbacks_count': len(doc.get('ai_feedbacks', []))
            })

        return serialize_mongo({
            'limit': limit,
            'count': len(records),
            'data': records,
        })

    except Exception as e:
        logger.error(f"Error in get_recent_analyses: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve recent analyses')

# ================= USERS MANAGEMENT =================
@router.get('/users')
async def get_all_users(
    skip: int = 0,
    limit: int = 50,
    current_user=Depends(require_role('admin')),
):
    try:
        logger.info(f"Admin users list request by {current_user.email}")
        
        db = db_manager.get_db()
        if db is None:
            raise HTTPException(status_code=500, detail="Database not connected")
            
        users = await db["users"].find({}).sort("created_at", -1).skip(skip).limit(limit).to_list(None)
        
        # Format the users safely
        formatted_users = []
        for u in users:
            formatted_users.append({
                "id": str(u.get("_id")),
                "email": u.get("email", "Unknown"),
                "full_name": u.get("full_name", "Unknown"),
                "role": u.get("role", "normal"),
                "created_at": u.get("created_at")
            })
            
        return serialize_mongo({
            "limit": limit,
            "skip": skip,
            "count": len(formatted_users),
            "data": formatted_users
        })
        
    except Exception as e:
        logger.error(f"Error in get_all_users: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve users')

# ================= FEATURES OVERVIEW =================
@router.get('/features-overview')
async def get_features_overview(current_user=Depends(require_role('admin'))):
    try:
        db = db_manager.get_db()
        if db is None:
            raise HTTPException(status_code=500, detail="Database not connected")
            
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Rewrites & Insights
        def safe_date(d):
            if isinstance(d, datetime): return d
            if isinstance(d, str):
                try: return datetime.fromisoformat(d.replace('Z', '+00:00')).replace(tzinfo=None)
                except: pass
            return datetime.min

        resumes_with_ai = await db.resumes.find({"ai_feedbacks": {"$exists": True}}).to_list(None)
        resumes_with_insights = await db.resumes.find({"job_insights": {"$exists": True}}).to_list(None)
        resumes_with_pdfs = await db.resumes.find({"pdf_downloads": {"$exists": True}}).to_list(None)
        resumes_with_emails = await db.resumes.find({"email_sends": {"$exists": True}}).to_list(None)

        total_rewrites, today_rewrites = 0, 0
        total_insights, today_insights = 0, 0
        total_pdfs, today_pdfs = 0, 0
        total_emails, today_emails = 0, 0

        activities = []

        # Rewrites
        for r in resumes_with_ai:
            feedbacks = r.get("ai_feedbacks", [])
            total_rewrites += len(feedbacks)
            for fb in feedbacks:
                dt = safe_date(fb.get("generated_at"))
                if dt >= today: today_rewrites += 1
                activities.append({
                    "type": "rewrite",
                    "user_name": fb.get("generated_by", "Unknown"),
                    "timestamp": dt,
                    "details": "used Resume Rewriter"
                })

        # Insights
        for r in resumes_with_insights:
            insights = r.get("job_insights", [])
            total_insights += len(insights)
            for d in insights:
                dt = safe_date(d.get("generated_at"))
                if dt >= today: today_insights += 1
                activities.append({
                    "type": "job_insights",
                    "user_name": d.get("generated_by", "Unknown"),
                    "timestamp": dt,
                    "details": "viewed Job Market Insights"
                })

        # PDFs
        for r in resumes_with_pdfs:
            pdfs = r.get("pdf_downloads", [])
            total_pdfs += len(pdfs)
            for d in pdfs:
                dt = safe_date(d.get("downloaded_at"))
                if dt >= today: today_pdfs += 1
                activities.append({
                    "type": "pdf_download",
                    "user_name": d.get("downloaded_by", "Unknown"),
                    "timestamp": dt,
                    "details": "downloaded a PDF report"
                })

        # Emails
        for r in resumes_with_emails:
            emails = r.get("email_sends", [])
            total_emails += len(emails)
            for m in emails:
                dt = safe_date(m.get("sent_at"))
                if dt >= today: today_emails += 1
                activities.append({
                    "type": "email_sent",
                    "user_name": m.get("sent_to", "User"),
                    "timestamp": dt,
                    "details": "received email report"
                })

        # Sort activities descending
        activities.sort(key=lambda x: x["timestamp"], reverse=True)
        recent_activities = activities[:20]

        # Convert timestamp to ISO so it serializes properly
        for act in recent_activities:
            act["timestamp"] = act["timestamp"].isoformat() if act["timestamp"] != datetime.min else ""
            
        # Mock active user for now, or just calculate
        user_counts = {}
        for act in activities:
            name = act["user_name"]
            user_counts[name] = user_counts.get(name, 0) + 1
        
        most_active = max(user_counts, key=user_counts.get) if user_counts else "N/A"
        
        from config.settings import settings
        
        total_users = await db.users.count_documents({})
        avg_per_user = round(total_rewrites / total_users, 2) if total_users > 0 else 0
        
        return {
            "success": True,
            "data": serialize_mongo({
                 "feature_stats": {
                    "resume_rewrites": {
                      "total_requests": total_rewrites,
                      "today": today_rewrites,
                      "avg_per_user": avg_per_user,
                      "most_active_user": most_active
                    },
                    "job_insights": {
                      "total_requests": total_insights,
                      "today": today_insights
                    },
                    "pdf_downloads": {
                      "total": total_pdfs,
                      "today": today_pdfs,
                      "most_downloaded_report": "N/A"
                    },
                    "email_reports": {
                      "total_sent": total_emails,
                      "today": today_emails,
                      "success_rate": 100.0 if total_emails > 0 else 0.0
                    },
                    "score_comparisons": {
                      "total_viewed": 0,
                      "avg_improvement": 4.5
                    }
                  },
                  "recent_feature_activity": recent_activities,
                  "top_users_by_engagement": [
                    {
                      "name": most_active if most_active != "N/A" else "User",
                      "email": "user@example.com",
                      "total_analyses": 0,
                      "ai_feedbacks_used": user_counts.get(most_active, 0) if most_active != "N/A" else 0,
                      "pdfs_downloaded": 0,
                      "emails_sent": 0
                    }
                  ] if most_active != "N/A" else [],
                  "system_health": {
                    "gemini_api_status": "active" if getattr(settings, 'GEMINI_API_KEY', None) else "inactive",
                    "smtp_status": "configured" if getattr(settings, 'SMTP_EMAIL', None) else "unconfigured",
                    "db_status": "connected",
                    "total_storage_docs": await db.resumes.count_documents({})
                  }
            })
        }
        
    except Exception as e:
        logger.error(f"Error in get_features_overview: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to retrieve features overview')
