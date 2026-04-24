import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import sys

# Create logs directory
LOG_DIR = Path(__file__).parent.parent / 'logs'
LOG_DIR.mkdir(exist_ok=True)

# Configure logger
logger = logging.getLogger('resume_analyzer')
logger.setLevel(logging.INFO)

# File handler (UTF-8 FIX)
fh = RotatingFileHandler(
    LOG_DIR / 'app.log',
    maxBytes=10 * 1024 * 1024,  # 10MB
    backupCount=5,
    encoding="utf-8"   # 🔥 IMPORTANT
)
fh.setLevel(logging.INFO)

# Console handler (UTF-8 FIX)
ch = logging.StreamHandler(sys.stdout)  # 🔥 IMPORTANT
ch.setLevel(logging.INFO)

# Formatter
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

fh.setFormatter(formatter)
ch.setFormatter(formatter)

# Prevent duplicate logs
if not logger.handlers:
    logger.addHandler(fh)
    logger.addHandler(ch)