from fastapi import FastAPI

from app.tools import forecast, productos, propuesta, correo, enviar_propuesta


app = FastAPI(
    title="Pulpo Tools Micro",
    description="Microservicio que expone las herramientas utilizadas por Pulpo.",
    version="0.1.0",
)

app.include_router(forecast.router)
app.include_router(productos.router)
app.include_router(propuesta.router)
app.include_router(correo.router)
app.include_router(enviar_propuesta.router)
