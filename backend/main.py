from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
from routes import auth_routes, analysis_routes, admin_routes, resume_routes, ai_routes, report_routes
from config.logger import logger
from config.database import db_manager
from datetime import datetime
import sys 

# ✅ FIX: UTF-8 encoding (arrow issue solve)
sys.stdout.reconfigure(encoding='utf-8')


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events."""
    # Startup
    logger.info("=" * 50)
    logger.info("AI Resume Analyzer Backend Starting...")
    logger.info("=" * 50)
    
    try:
        # Connect to database
        await db_manager.connect()

        # ✅ backward compatibility safe
        from config import database
        database.db = db_manager.db
        database.client = db_manager.client
        
        logger.info("✓ MongoDB connection successful")

    except Exception as e:
        logger.error(f"✗ MongoDB connection failed: {str(e)}")
        logger.warning("Backend started without database. Analysis will fail.")
    
    yield
    
    # Shutdown
    try:
        await db_manager.disconnect()
        logger.info("✓ MongoDB connection closed")
    except Exception as e:
        logger.error(f"Error closing database: {str(e)}")

    logger.info("Backend stopped")


app = FastAPI(
    title='AI Resume Analyzer',
    description='Intelligent resume evaluation using advanced NLP and ATS simulation',
    version='1.0.0',
    docs_url='/docs',
    redoc_url='/redoc',
    openapi_url='/openapi.json',
    lifespan=lifespan,
)


# ============================================================================
# MIDDLEWARE CONFIGURATION
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start_time = datetime.utcnow()
    
    try:
        response = await call_next(request)
        duration = (datetime.utcnow() - start_time).total_seconds()
        
        logger.info(
            f"{request.method:6s} {request.url.path:40s} "
            f"→ {response.status_code:3d} ({duration:.3f}s)"
        )
        
        return response
        
    except Exception as e:
        duration = (datetime.utcnow() - start_time).total_seconds()
        logger.error(
            f"{request.method:6s} {request.url.path:40s} "
            f"→ ERROR ({duration:.3f}s): {str(e)}"
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={'detail': 'Internal server error'},
        )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error on {request.url.path}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={'detail': exc.errors()},
    )


# ============================================================================
# ROUTE REGISTRATION
# ============================================================================

app.include_router(auth_routes.router)
app.include_router(resume_routes.router)
app.include_router(analysis_routes.router)
app.include_router(ai_routes.router)
app.include_router(admin_routes.router)
app.include_router(report_routes.router)


# ============================================================================
# HEALTH CHECK & INFO ENDPOINTS
# ============================================================================

@app.get('/', tags=['info'])
async def root():
    return {
        'name': 'AI Resume Analyzer',
        'version': '1.0.0',
        'status': 'running',
        'documentation': '/docs',
        'timestamp': datetime.utcnow().isoformat(),
    }


@app.get('/health', tags=['info'])
async def health_check():
    try:
        if db_manager.client:
            await db_manager.client.admin.command('ping')
            db_status = 'connected'
        else:
            db_status = 'disconnected'
    except Exception:
        db_status = 'disconnected'
    
    return {
        'status': 'healthy' if db_status == 'connected' else 'degraded',
        'service': 'AI Resume Analyzer API',
        'version': '1.0.0',
        'database': db_status,
        'timestamp': datetime.utcnow().isoformat(),
    }


@app.get('/info', tags=['info'])
async def get_api_info():
    return {
        'name': 'AI Resume Analyzer',
        'version': '1.0.0',
        'description': 'Intelligent resume evaluation using advanced NLP and ATS simulation',
        'features': [
            'Resume upload and parsing (PDF/DOCX)',
            'Intelligent skill extraction (60+ tech skills)',
            'ATS compatibility checking',
            'Job-level specific analysis (7 career levels)',
            'Semantic similarity matching',
            'Selection probability prediction',
            'Admin dashboard with analytics',
        ],
        'endpoints': {
            'auth': '/api/auth/*',
            'resume': '/api/resume/*',
            'analysis': '/api/analysis/*',
            'admin': '/api/admin/*',
        },
        'documentation': {
            'swagger': '/docs',
            'redoc': '/redoc',
            'openapi': '/openapi.json',
        },
        'timestamp': datetime.utcnow().isoformat(),
    }