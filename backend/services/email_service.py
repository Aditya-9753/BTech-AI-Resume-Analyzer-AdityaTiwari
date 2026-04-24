import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from io import BytesIO
from config.settings import settings
from config.logger import logger

class EmailService:
    def __init__(self):
        self.smtp_server = settings.SMTP_SERVER    # "smtp.gmail.com"
        self.smtp_port = settings.SMTP_PORT        # 587
        self.sender_email = settings.SMTP_EMAIL
        self.sender_password = settings.SMTP_APP_PASSWORD

    async def send_pdf_report(
        self,
        recipient_email: str,
        recipient_name: str,
        pdf_buffer: BytesIO,
        analysis_summary: dict
    ) -> bool:
        """
        Sends PDF as email attachment.
        """
        # Gmail Setup: Settings → Security → 2FA ON → App Passwords
        # → Generate 16-char password → paste in SMTP_APP_PASSWORD in .env
        
        if not self.sender_email or not self.sender_password:
            logger.error("SMTP credentials missing. Configure SMTP_EMAIL and SMTP_APP_PASSWORD")
            return False
            
        try:
            msg = MIMEMultipart('mixed')
            msg['Subject'] = 'Your AI Resume Analysis Report'
            msg['From'] = f"AI Resume Analyzer <{self.sender_email}>"
            msg['To'] = recipient_email
            
            match_score = analysis_summary.get('match_score', 0)
            ats_score = analysis_summary.get('ats_score', 0)
            suggestions = analysis_summary.get('suggestions', [])[:3]
            prob = analysis_summary.get('selection_probability', 'N/A')
            
            sug_html = ''.join([f"<li>{s}</li>" for s in suggestions])
            
            html = f"""
            <html>
              <head>
                <style>
                  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #1e293b; line-height: 1.6; padding: 20px; }}
                  .container {{ max-width: 600px; margin: 0 auto; background: #ffffff; padding: 30px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; }}
                  .header {{ background: #3b82f6; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; margin: -30px -30px 20px -30px; }}
                  .score-box {{ display: flex; justify-content: space-between; background: #f8fafc; border-radius: 8px; padding: 15px; margin: 20px 0; border: 1px solid #e2e8f0; }}
                  .score-item {{ text-align: center; flex: 1; }}
                  .score-val {{ font-size: 24px; font-weight: bold; color: #0f172a; }}
                  .score-lbl {{ font-size: 12px; color: #64748b; text-transform: uppercase; }}
                  .footer {{ margin-top: 30px; text-align: center; font-size: 12px; color: #94a3b8; }}
                </style>
              </head>
              <body>
                <div class="container">
                  <div class="header">
                    <h2>🚀 Resume Analysis Complete</h2>
                  </div>
                  <p>Hi {recipient_name},</p>
                  <p>Your resume has been successfully analyzed by our AI pipeline. Here's a quick summary of your results:</p>
                  
                  <div class="score-box">
                    <div class="score-item">
                      <div class="score-val" style="color: #3b82f6;">{match_score}%</div>
                      <div class="score-lbl">Match Score</div>
                    </div>
                    <div class="score-item">
                      <div class="score-val" style="color: #10b981;">{ats_score}%</div>
                      <div class="score-lbl">ATS Check</div>
                    </div>
                    <div class="score-item">
                      <div class="score-val" style="color: #8b5cf6;">{prob}%</div>
                      <div class="score-lbl">Hire Prob.</div>
                    </div>
                  </div>
                  
                  <h3>Top Improvement Areas:</h3>
                  <ul>
                    {sug_html}
                  </ul>
                  
                  <p><strong>Your full detailed report is attached below as a PDF.</strong></p>
                  <p>Best regards,<br>AI Resume Analyzer Team</p>
                  
                  <div class="footer">
                    &copy; 2026 AI Resume Analyzer<br>Confidential analysis report.
                  </div>
                </div>
              </body>
            </html>
            """
            
            msg.attach(MIMEText(html, 'html'))
            
            pdf_attachment = MIMEApplication(pdf_buffer.getvalue(), _subtype="pdf")
            pdf_attachment.add_header('Content-Disposition', 'attachment', filename='Resume_Analysis_Report.pdf')
            msg.attach(pdf_attachment)
            
            context = ssl.create_default_context()
            
            logger.info(f"Connecting to SMTP {self.smtp_server}:{self.smtp_port}")
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
                
            logger.info(f"Report emailed successfully to {recipient_email}")
            return True
            
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return False
