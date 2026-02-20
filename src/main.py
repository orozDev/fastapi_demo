from fastapi import FastAPI
import uvicorn

app = FastAPI(debug=True)
app.include_router(prefix="/api/v1")


@app.get('api/v1/health/')
async def get():
    return {'detail': 'Server is ok'}

if __name__ == '__main__':
    uvicorn.run("main:app", reload=True, port=8000)