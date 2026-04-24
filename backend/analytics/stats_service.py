from config.database import db_manager
from datetime import datetime, timedelta
from typing import Dict, Any, List
from config.logger import logger


async def get_stats_summary() -> Dict[str, Any]:
    """
    Retrieve comprehensive statistics summary for the application.

    Returns:
        Dictionary containing various statistics
    """
    try:
        total_users = await db_manager.db.users.count_documents({})
        total_resumes = await db_manager.db.resumes.count_documents({})
        total_analyses = total_resumes

        # Recent analyses (last 7 days)
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        recent_analyses = await db_manager.db.resumes.count_documents({
            'created_at': {'$gte': seven_days_ago}
        })

        # Average match score
        avg_score_pipeline = [
            {'$group': {'_id': None, 'avg_score': {'$avg': '$analysis.match_score'}}}
        ]
        avg_score_result = await db_manager.db.resumes.aggregate(avg_score_pipeline).to_list(None)
        avg_match_score = avg_score_result[0]['avg_score'] if avg_score_result else 0

        # Top performing resumes
        top_resumes_pipeline = [
            {'$sort': {'analysis.match_score': -1}},
            {'$limit': 5},
            {'$project': {'filename': 1, 'analysis.match_score': 1, 'created_at': 1}}
        ]
        top_resumes = await db_manager.db.resumes.aggregate(top_resumes_pipeline).to_list(None)

        return {
            'total_users': total_users,
            'total_resumes': total_resumes,
            'total_analyses': total_analyses,
            'recent_analyses_7d': recent_analyses,
            'average_match_score': round(avg_match_score, 2),
            'top_performing_resumes': [
                {
                    'filename': r['filename'],
                    'score': r['analysis']['match_score'],
                    'date': r['created_at'].isoformat()
                } for r in top_resumes
            ]
        }
    except Exception as e:
        logger.error(f"Error retrieving stats summary: {str(e)}")
        return {
            'total_users': 0,
            'total_resumes': 0,
            'total_analyses': 0,
            'recent_analyses_7d': 0,
            'average_match_score': 0,
            'top_performing_resumes': []
        }


async def get_skill_gap_data(limit: int = 10) -> List[Dict[str, Any]]:
    """
    Retrieve most common skill gaps across all resumes.

    Args:
        limit: Maximum number of skills to return

    Returns:
        List of skill gap data
    """
    try:
        pipeline = [
            {'$unwind': '$analysis.extracted_skills'},
            {'$group': {'_id': '$analysis.extracted_skills', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': limit}
        ]
        result = await db_manager.db.resumes.aggregate(pipeline).to_list(None)
        return [{'skill': r['_id'], 'gap_count': r['count']} for r in result]
    except Exception as e:
        logger.error(f"Error retrieving skill gap data: {str(e)}")
        return []


async def get_score_distribution() -> List[Dict[str, Any]]:
    """
    Retrieve distribution of match scores using bucket aggregation.

    Returns:
        List of score distribution buckets
    """
    try:
        pipeline = [
            {
                '$bucket': {
                    'groupBy': '$analysis.match_score',
                    'boundaries': [0, 20, 40, 60, 80, 100],
                    'default': 'other',
                    'output': {
                        'count': {'$sum': 1},
                        'avg_score': {'$avg': '$analysis.match_score'},
                        'min_score': {'$min': '$analysis.match_score'},
                        'max_score': {'$max': '$analysis.match_score'}
                    }
                }
            }
        ]
        result = await db_manager.db.resumes.aggregate(pipeline).to_list(None)
        return [
            {
                'range': f"{r['_id']}-{r['_id'] + 20}" if r['_id'] != 'other' else 'other',
                'count': r['count'],
                'avg_score': round(r['avg_score'], 2),
                'min_score': r['min_score'],
                'max_score': r['max_score']
            } for r in result
        ]
    except Exception as e:
        logger.error(f"Error retrieving score distribution: {str(e)}")
        return []


async def get_user_engagement_metrics() -> Dict[str, Any]:
    """
    Calculate user engagement metrics.

    Returns:
        Dictionary with engagement statistics
    """
    try:
        # Average resumes per user
        user_resume_pipeline = [
            {'$group': {'_id': '$user_id', 'resume_count': {'$sum': 1}}},
            {'$group': {'_id': None, 'avg_resumes': {'$avg': '$resume_count'}}}
        ]
        avg_resumes_result = await db_manager.db.resumes.aggregate(user_resume_pipeline).to_list(None)
        avg_resumes_per_user = avg_resumes_result[0]['avg_resumes'] if avg_resumes_result else 0

        # Most active users
        active_users_pipeline = [
            {'$group': {'_id': '$user_id', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 10}
        ]
        active_users = await db_manager.db.resumes.aggregate(active_users_pipeline).to_list(None)

        return {
            'avg_resumes_per_user': round(avg_resumes_per_user, 2),
            'most_active_users': [
                {'user_id': r['_id'], 'resume_count': r['count']} for r in active_users
            ]
        }
    except Exception as e:
        logger.error(f"Error retrieving user engagement metrics: {str(e)}")
        return {'avg_resumes_per_user': 0, 'most_active_users': []}
