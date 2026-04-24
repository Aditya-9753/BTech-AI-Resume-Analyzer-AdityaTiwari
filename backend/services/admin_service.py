from datetime import datetime, timedelta
from typing import Dict, Any, List
from config.database import db_manager
from config.logger import logger
from bson import ObjectId


# ✅ Safe DB getter
def get_db_safe():
    try:
        return db_manager.get_db()
    except Exception:
        return None


async def get_admin_stats() -> Dict[str, Any]:
    try:
        db = get_db_safe()
        if not db:
            return {}

        total_users = await db["users"].count_documents({})
        total_resumes = await db["resumes"].count_documents({})

        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        recent_analyses = await db["resumes"].count_documents({
            'created_at': {'$gte': seven_days_ago}
        })

        pipeline = [
            {'$group': {
                '_id': None,
                'avg_score': {'$avg': '$analysis.match_score'}
            }}
        ]

        avg_result = await db["resumes"].aggregate(pipeline).to_list(1)
        average_score = avg_result[0]['avg_score'] if avg_result else 0

        return {
            'total_users': total_users,
            'total_resumes': total_resumes,
            'total_analyses': total_resumes,
            'recent_analyses_7d': recent_analyses,
            'average_score': round(average_score, 2),
            'timestamp': datetime.utcnow().isoformat()
        }

    except Exception as e:
        logger.error(f"Admin stats error: {str(e)}")
        return {}


async def get_score_distribution() -> List[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return []

        pipeline = [
            {'$group': {
                '_id': None,
                'excellent': {'$sum': {'$cond': [{'$gte': ['$analysis.match_score', 80]}, 1, 0]}},
                'good': {'$sum': {'$cond': [{'$and': [
                    {'$gte': ['$analysis.match_score', 60]},
                    {'$lt': ['$analysis.match_score', 80]}
                ]}, 1, 0]}},
                'average': {'$sum': {'$cond': [{'$and': [
                    {'$gte': ['$analysis.match_score', 40]},
                    {'$lt': ['$analysis.match_score', 60]}
                ]}, 1, 0]}},
                'poor': {'$sum': {'$cond': [{'$lt': ['$analysis.match_score', 40]}, 1, 0]}}
            }}
        ]

        result = await db["resumes"].aggregate(pipeline).to_list(1)

        if result:
            data = result[0]
            return [
                {'range': '80-100%', 'count': data.get('excellent', 0)},
                {'range': '60-79%', 'count': data.get('good', 0)},
                {'range': '40-59%', 'count': data.get('average', 0)},
                {'range': '<40%', 'count': data.get('poor', 0)}
            ]

        return []

    except Exception as e:
        logger.error(f"Score distribution error: {str(e)}")
        return []


async def get_mode_distribution() -> List[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return []

        pipeline = [
            {'$group': {'_id': '$mode', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}}
        ]

        result = await db["resumes"].aggregate(pipeline).to_list(None)

        return [
            {'name': item['_id'] or 'Normal', 'value': item['count']}
            for item in result
        ]

    except Exception as e:
        logger.error(f"Mode distribution error: {str(e)}")
        return []


async def get_top_skills() -> List[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return []

        pipeline = [
            {'$unwind': '$analysis.found_keywords'},
            {'$group': {'_id': '$analysis.found_keywords', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 20}
        ]

        result = await db["resumes"].aggregate(pipeline).to_list(20)

        return [
            {'skill': item['_id'], 'frequency': item['count']}
            for item in result if item['_id']
        ]

    except Exception as e:
        logger.error(f"Top skills error: {str(e)}")
        return []


async def get_all_users(skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
    try:
        db = get_db_safe()
        if not db:
            return []

        cursor = db["users"].find({}).skip(skip).limit(limit)
        users = await cursor.to_list(length=limit)

        result = []
        for user in users:
            result.append({
                'id': str(user['_id']),
                'email': user.get('email'),
                'full_name': user.get('full_name'),
                'is_admin': user.get('is_admin', False),
            })

        return result

    except Exception as e:
        logger.error(f"Get users error: {str(e)}")
        return []


async def make_admin(user_id: str) -> bool:
    try:
        db = get_db_safe()
        if not db:
            return False

        result = await db["users"].update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'is_admin': True}}
        )

        return result.modified_count > 0

    except Exception as e:
        logger.error(f"Make admin error: {str(e)}")
        return False


async def revoke_admin(user_id: str) -> bool:
    try:
        db = get_db_safe()
        if not db:
            return False

        result = await db["users"].update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'is_admin': False}}
        )

        return result.modified_count > 0

    except Exception as e:
        logger.error(f"Revoke admin error: {str(e)}")
        return False