from fastapi import FastAPI

from app.routers import dataset_schema
from app.routers import datasets
from app.routers.admin import dataset_themes

'''
Crtl + Shft + ñ
python -m uvicorn app.main:app --reload
'''

app = FastAPI(
    title='GeoData Intelligence',
    description='AI-Assisted Geospatial Data Harmonisation Platform',
    version='0.1.0',
)

app.include_router(dataset_schema.router)
app.include_router(datasets.router)
app.include_router(dataset_themes.router)

@app.get('/')
def root():
    return {
        'message':'Welcome to GeoData Intelligence API',
        'status':'running'
    }

@app.get('/health')
def health_check():
    return {
        'status':'healthy'
    }