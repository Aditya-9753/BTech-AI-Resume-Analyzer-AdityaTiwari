import json
from pathlib import Path
from typing import Dict, Optional, List
from config.logger import logger


JOB_PROFILES_DIR = Path(__file__).resolve().parent.parent / 'job_profiles'


# ✅ Cache (performance boost 🚀)
PROFILE_CACHE = {}


def _normalize(job_level: str) -> str:
    return job_level.strip().lower().replace('-', '_').replace(' ', '_')


def _load_profile(job_level: str) -> Optional[Dict]:
    """Load job profile JSON with caching + error handling."""
    try:
        normalized = _normalize(job_level)

        # 🔥 CACHE HIT
        if normalized in PROFILE_CACHE:
            return PROFILE_CACHE[normalized]

        path = JOB_PROFILES_DIR / f'{normalized}.json'

        if not path.exists():
            logger.warning(f"Job profile not found: {normalized}")
            return None

        profile = json.loads(path.read_text(encoding='utf-8'))

        # 🔥 Handle list of profiles (merge them)
        if isinstance(profile, list):
            if not profile:
                return None
            
            # Use the first one as a base, but merge skills
            base = profile[0].copy()
            all_required = set()
            all_preferred = set()
            min_exp = 99
            
            for p in profile:
                all_required.update([s.lower() for s in p.get('required_skills', [])])
                all_preferred.update([s.lower() for s in p.get('preferred_skills', [])])
                
                exp = p.get('experience', {})
                if isinstance(exp, dict):
                    m = exp.get('min_years', 0)
                    if m < min_exp:
                        min_exp = m
            
            base['required_skills'] = list(all_required)
            base['preferred_skills'] = list(all_preferred)
            base['experience_years'] = min_exp if min_exp != 99 else 0
            profile = base

        # 🔥 SAVE TO CACHE
        PROFILE_CACHE[normalized] = profile

        logger.info(f"Loaded job profile: {normalized}")
        return profile

    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in job profile {job_level}: {str(e)}")
        return None

    except Exception as e:
        logger.error(f"Error loading job profile {job_level}: {str(e)}")
        return None


def get_job_profile(job_level: Optional[str]) -> Optional[Dict]:
    """Get job profile by level name."""
    if not job_level:
        return None
    return _load_profile(job_level)


def get_all_job_levels() -> List[Dict[str, str]]:
    """Get list of all available job levels."""
    try:
        if not JOB_PROFILES_DIR.exists():
            logger.warning("Job profiles directory not found")
            return []

        levels = []

        for file in JOB_PROFILES_DIR.glob('*.json'):
            try:
                level_id = file.stem
                level_name = level_id.replace('_', ' ').title()

                levels.append({
                    'id': level_id,
                    'name': level_name,
                })

            except Exception as e:
                logger.warning(f"Error processing file {file.name}: {str(e)}")

        logger.info(f"Found {len(levels)} job levels")

        return sorted(levels, key=lambda x: x['name'])

    except Exception as e:
        logger.error(f"Error loading job levels: {str(e)}")
        return []