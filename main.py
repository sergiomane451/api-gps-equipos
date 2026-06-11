from fastapi import FastAPI
from datetime import datetime
import random
import asyncio

app = FastAPI(
    title="API GPS Equipos",
    description="API que genera eventos GPS simulados automáticamente cada 1 minuto",
    version="1.0.0"
)

equipos = ["CAM_001", "CAM_002", "CAM_003", "CAM_004", "CAM_005"]
estados = ["OPERATIVO", "DETENIDO", "FALLA"]

historico_eventos = []


def generar_eventos_gps():
    eventos = []

    for equipo in equipos:
        evento = {
            "equipo_id": equipo,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "latitud": round(random.uniform(-12.0, -8.0), 6),
            "longitud": round(random.uniform(-78.5, -76.0), 6),
            "velocidad": random.randint(0, 90),
            "estado": random.choice(estados)
        }

        eventos.append(evento)

    return eventos


async def generar_automaticamente():

    # Genera el primer lote apenas inicia la API
    nuevos_eventos = generar_eventos_gps()
    historico_eventos.extend(nuevos_eventos)

    print(f"Primer lote generado: {len(nuevos_eventos)}")
    print(f"Total acumulado: {len(historico_eventos)}")

    while True:

        # Espera 60 segundos porque el caso indica que llegan eventos cada minuto
        await asyncio.sleep(60)

        nuevos_eventos = generar_eventos_gps()
        historico_eventos.extend(nuevos_eventos)

        print(f"Se generaron {len(nuevos_eventos)} eventos GPS")
        print(f"Total acumulado: {len(historico_eventos)}")


@app.on_event("startup")
async def iniciar_generador():
    asyncio.create_task(generar_automaticamente())


@app.get("/")
def home():
    return {
        "mensaje": "API GPS funcionando correctamente",
        "descripcion": "La API genera eventos GPS automáticamente cada 60 segundos",
        "total_eventos": len(historico_eventos),
        "endpoints": [
            "/gps/ultimo",
            "/gps/lote",
            "/gps/historico",
            "/gps/total"
        ]
    }


@app.get("/gps/ultimo")
def obtener_ultimo_evento():
    if not historico_eventos:
        return {
            "mensaje": "Aún no hay eventos generados"
        }

    return historico_eventos[-1]


@app.get("/gps/lote")
def obtener_lote_actual():
    if not historico_eventos:
        return {
            "mensaje": "Aún no hay eventos generados",
            "eventos": []
        }

    return {
        "total_eventos_lote": min(len(historico_eventos), len(equipos)),
        "eventos": historico_eventos[-len(equipos):]
    }


@app.get("/gps/historico")
def obtener_historico():
    return {
        "total_eventos": len(historico_eventos),
        "eventos": historico_eventos
    }


@app.get("/gps/total")
def obtener_total():
    return {
        "total_eventos": len(historico_eventos)
    }