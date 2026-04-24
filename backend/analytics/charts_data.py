from datetime import datetime, timedelta
from typing import List, Dict, Any
from config.database import db_manager
from config.logger import logger


async def get_resume_uploads_chart_data(days: int = 30) -> List[Dict[str, Any]]:
    """
    Retrieve daily resume upload counts for the specified number of days.

    Args:
        days: Number of days to look back from today

    Returns:
        List of dictionaries with 'date' and 'uploads' keys
    """
    try:
        pipeline = [
            {
                '$match': {
                    'created_at': {
                        '$gte': datetime.utcnow() - timedelta(days=days)
                    }
                }
            },
            {
                '$group': {
                    '_id': {
                        '$dateToString': {
                            'format': '%Y-%m-%d',
                            'date': '$created_at'
                        }
                    },
                    'count': {'$sum': 1}
                }
            },
            {'$sort': {'_id': 1}}
        ]

        result = await db_manager.db.resumes.aggregate(pipeline).to_list(None)
        return [{'date': r['_id'], 'uploads': r['count']} for r in result]
    except Exception as e:
        logger.error(f"Error retrieving resume uploads chart data: {str(e)}")
        return []


async def get_match_score_distribution() -> List[Dict[str, Any]]:
    """
    Retrieve distribution of match scores across all resumes.

    Returns:
        List of dictionaries with 'range' and 'count' keys
    """
    try:
        pipeline = [
            {
                '$group': {
                    '_id': {
                        '$switch': {
                            'branches': [
                                {'case': {'$lte': ['$analysis.match_score', 20]}, 'then': '0-20'},
                                {'case': {'$lte': ['$analysis.match_score', 40]}, 'then': '20-40'},
                                {'case': {'$lte': ['$analysis.match_score', 60]}, 'then': '40-60'},
                                {'case': {'$lte': ['$analysis.match_score', 80]}, 'then': '60-80'},
                            ],
                            'default': '80-100'
                        }
                    },
                    'count': {'$sum': 1}
                }
            },
            {'$sort': {'_id': 1}}
        ]

        result = await db_manager.db.resumes.aggregate(pipeline).to_list(None)
        return [{'range': r['_id'], 'count': r['count']} for r in result]
    except Exception as e:
        logger.error(f"Error retrieving match score distribution: {str(e)}")
        return []


async def get_skill_trends_over_time(days: int = 90) -> List[Dict[str, Any]]:
    """
    Analyze skill trends over the specified period.

    Args:
        days: Number of days to analyze

    Returns:
        List of skill trend data
    """
    try:
        pipeline = [
            {
                '$match': {
                    'created_at': {'$gte': datetime.utcnow() - timedelta(days=days)}
                }
            },
            {'$unwind': '$analysis.extracted_skills'},
            {
                '$group': {
                    '_id': {
                        'skill': '$analysis.extracted_skills',
                        'week': {
                            '$dateToString': {
                                'format': '%Y-%U',
                                'date': '$created_at'
                            }
                        }
                    },
                    'count': {'$sum': 1}
                }
            },
            {
                '$group': {
                    '_id': '$_id.skill',
                    'weekly_counts': {
                        '$push': {
                            'week': '$_id.week',
                            'count': '$count'
                        }
                    },
                    'total_count': {'$sum': '$count'}
                }
            },
            {'$sort': {'total_count': -1}},
            {'$limit': 20}
        ]

        result = await db_manager.db.resumes.aggregate(pipeline).to_list(None)
        return [
            {
                'skill': r['_id'],
                'total_count': r['total_count'],
                'weekly_trends': r['weekly_counts']
            } for r in result
        ]
    except Exception as e:
        logger.error(f"Error retrieving skill trends: {str(e)}")
        return []


async def get_user_activity_heatmap() -> List[Dict[str, Any]]:
    """
    Generate user activity heatmap data.

    Returns:
        List of activity data points
    """
    try:
        pipeline = [
            {
                '$group': {
                    '_id': {
                        'hour': {'$hour': '$created_at'},
                        'day': {'$dayOfWeek': '$created_at'}
                    },
                    'count': {'$sum': 1}
                }
            },
            {'$sort': {'count': -1}}
        ]

        result = await db_manager.db.resumes.aggregate(pipeline).to_list(None)
        return [
            {
                'hour': r['_id']['hour'],
                'day': r['_id']['day'],
                'count': r['count']
            } for r in result
        ]
    except Exception as e:
        logger.error(f"Error retrieving activity heatmap: {str(e)}")
        return []

async def get_ai_feedback_usage_by_user() -> List[Dict[str, Any]]:
    """
    Get the top users by AI feedback usage.
    """
    try:
        pipeline = [
            {
                '$match': {
                    'ai_feedbacks': {'$exists': True, '$ne': []}
                }
            },
            {'$unwind': '$ai_feedbacks'},
            {
                '$group': {
                    '_id': '$ai_feedbacks.generated_by',
                    'count': {'$sum': 1}
                }
            },
            {
                '$match': {
                    '_id': {'$ne': None}
                }
            },
            {'$sort': {'count': -1}},
            {'$limit': 15}
        ]

        result = await db_manager.db.resumes.aggregate(pipeline).to_list(None)
        return [{'user': r['_id'], 'feedbacks': r['count']} for r in result]
    except Exception as e:
        logger.error(f"Error retrieving AI feedback usage: {str(e)}")
        return []
