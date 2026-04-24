import pytest
from services.analysis_service import run_analysis

@pytest.mark.asyncio
async def test_run_analysis_normal():
    fake_text = 'Python developer with 4 years of experience in Django, REST, AWS, Docker. Masters degree.'
    result = await run_analysis('userid1', 'test_resume.txt', fake_text, mode='normal')
    assert result['mode'] == 'normal'
    assert 0 <= result['match_score'] <= 100
    assert result['selection_probability'] <= 100

@pytest.mark.asyncio
async def test_run_analysis_job_level_mid():
    fake_text = 'Senior developer with 8 years of experience in Python, Kubernetes, AWS, microservices, leadership. Master degree.'
    result = await run_analysis('userid2', 'test_resume.txt', fake_text, mode='job-level', job_level='mid-level')
    assert result['mode'] == 'job-level'
    assert result['job_level'] == 'mid-level'
    assert 'missing_skills' in result
