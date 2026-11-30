from fastapi import FastAPI

app = FastAPI(title='Inventory API')

@app.get('/')
def hello():
    return {'message': 'Hello, inventory!'}