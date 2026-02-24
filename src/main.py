from fastapi import FastAPI, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from typing import Callable
from logging.config import dictConfig
import os
import uvicorn
import logging

from starlette.staticfiles import StaticFiles

from packages.database import test_connection, engine, create_tables
from src.packages.log_settings import LOGGING_CONFIG

load_dotenv()

dictConfig(LOGGING_CONFIG)

logger = logging.getLogger(__name__)


PORT = int(os.getenv('PORT', 8000))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for FastAPI.
    Code before yield runs on startup.
    Code after yield runs on shutdown.
    """
    # Startup
    logger.info('🚀 Starting up...')

    # Test database connection
    if await test_connection():
        logger.info('✅ Database connected')
    else:
        logger.error('❌ Database connection failed')
        raise Exception('Cannot connect to database')

    # Create tables
    await create_tables()

    logger.info(f'🟢 Server is running on http://localhost:{PORT}/')
    logger.info(f'🟢 Docs url is on http://localhost:{PORT}/api/v1/docs')

    yield

    # Shutdown
    logger.info('🛑 Shutting down...')
    engine.dispose()
    logger.info('✅ Database connections closed')


app = FastAPI(
    title='E-Commerce API',
    description='A comprehensive e-commerce REST API',
    version='1.0.0',
    docs_url='/api/v1/swagger',
    lifespan=lifespan
)

app.mount('/static', StaticFiles(directory='static'), name='static')
app.mount('/media', StaticFiles(directory='media'), name='media')

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        'http://localhost:3000',
        'http://localhost:8000',
        'http://127.0,0.1:8000',
        'http://127.0,0.1:8000',
    ],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=[
        'accept',
        'accept-encoding',
        'authorization',
        'content-type',
        'dnt',
        'origin',
        'user-agent',
        'x-csrftoken',
        'x-requested-with',
    ],
)

# app.include_router(prefix='/api/v1')


@app.get('api/v1/health/')
async def get(test_db: Callable = Depends(test_connection)):
    return {
        'is_server_ok': True,
        'is_db_ok': test_db(),
        'status': status.HTTP_200_OK,
    }


if __name__ == '__main__':
    uvicorn.run('main:app', reload=True, port=PORT)