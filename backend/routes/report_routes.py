from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from bson import ObjectId

from config.database import db_manager
from config.logger import logger
from services.auth_service import get_user_by_email
from utils.security import decode_access_token
from fastapi.security import OAuth2PasswordBearer
from services.pdf_report_service import generate_resume_pdf
from services.email_service import EmailService
from pydantic import BaseModel

class EmailRequest(BaseModel):
    analysis_id: str
    recipient_email: str

router = APIRouter(prefix='/api/report', tags=['report'])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/auth/login')

async def get_current_user(token: str = Depends(oauth2_scheme)):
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

@router.get('/download/{analysis_id}')
async def download_pdf_report(
    analysis_id: str,
    current_user=Depends(get_current_user)
):
    """
    Generate and stream a PDF report for a given analysis ID.
    """
    try:
        if not ObjectId.is_valid(analysis_id):
            raise HTTPException(status_code=400, detail='Invalid analysis ID format')
            
        # Fetch Resume Output
        doc = await db_manager.db.resumes.find_one({
            '_id': ObjectId(analysis_id),
            'user_id': str(current_user.id)
        })
        
        if not doc:
            raise HTTPException(status_code=404, detail='Analysis not found or permission denied')
            
        analysis_data = doc.get('analysis', {})
        analysis_data['created_at'] = doc.get('created_at') # Append date for report
        
        user_name = current_user.full_name or "Valued User"
        from datetime import datetime
        
        # Update database with download tracking
        await db_manager.db.resumes.update_one(
            {'_id': ObjectId(analysis_id)},
            {
               '$push': {
                   'pdf_downloads': {
                       'downloaded_at': datetime.utcnow(),
                       'downloaded_by': user_name,
                       'user_id': str(current_user.id)
                    }
               },
               '$set': {
                   'last_pdf_downloaded_by': user_name,
                   'last_pdf_download_time': datetime.utcnow()
               }
            }
        )
        
        # Generate PDF Bytes
        pdf_buffer = generate_resume_pdf(analysis_data, user_name)
        
        # Stream response
        return Response(
            content=pdf_buffer.getvalue(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=AI_Resume_Report_{analysis_id}.pdf"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating PDF report: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to generate PDF document')

@router.post('/send-email')
async def send_pdf_report_email(
    request: EmailRequest,
    current_user=Depends(get_current_user)
):
    try:
        from bson import ObjectId
        if not ObjectId.is_valid(request.analysis_id):
            raise HTTPException(status_code=400, detail='Invalid analysis ID format')
            
        # Fetch analysis
        doc = await db_manager.db.resumes.find_one({
            '_id': ObjectId(request.analysis_id),
            'user_id': str(current_user.id)
        })
        
        if not doc:
            raise HTTPException(status_code=404, detail='Analysis not found')
            
        analysis_data = doc.get('analysis', {})
        analysis_data['created_at'] = doc.get('created_at')
        
        user_name = current_user.full_name or "Valued User"
        recipient = request.recipient_email
        
        # Generate PDF Bytes
        pdf_buffer = generate_resume_pdf(analysis_data, user_name)
        
        # Send Email
        from services.email_service import EmailService
        email_svc = EmailService()
        
        success = await email_svc.send_pdf_report(
            recipient_email=recipient,
            recipient_name=user_name,
            pdf_buffer=pdf_buffer,
            analysis_summary=analysis_data
        )
        
        if not success:
            raise HTTPException(status_code=500, detail='Failed to send email. Ensure SMTP_EMAIL and SMTP_APP_PASSWORD are set in the .env file and are correct.')
            
        from datetime import datetime
        # Update database with email tracking
        await db_manager.db.resumes.update_one(
            {'_id': ObjectId(request.analysis_id)},
            {
               '$push': {
                   'email_sends': {
                       'sent_at': datetime.utcnow(),
                       'sent_to': recipient,
                       'user_id': str(current_user.id)
                    }
               }
            }
        )
        
        return {"success": True, "message": "Email sent successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending PDF email: {str(e)}")
        raise HTTPException(status_code=500, detail='Failed to send email document')
