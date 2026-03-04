# backend/app/controllers/export_controller.py
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from typing import Optional
from app.services.export_service import ExportService

router = APIRouter(prefix="/api/v1/export", tags=["Exportación"])
export_service = ExportService()

# Datos mock con columna 'Fecha'
MOCK_DATA = [
    {"ID_Solicitud": "REQ-001", "Area": "RRHH", "Estado": "Completado", "SLA": "Cumple", "Dias": 2, "Fecha": "2026-02-15"},
    {"ID_Solicitud": "REQ-002", "Area": "TI", "Estado": "Retrasado", "SLA": "Vencido", "Dias": 8, "Fecha": "2026-02-18"},
    {"ID_Solicitud": "REQ-003", "Area": "Finanzas", "Estado": "En Proceso", "SLA": "Cumple", "Dias": 1, "Fecha": "2026-03-01"},
    {"ID_Solicitud": "REQ-004", "Area": "Operaciones", "Estado": "Completado", "SLA": "Cumple", "Dias": 3, "Fecha": "2026-03-02"},
    {"ID_Solicitud": "REQ-005", "Area": "RRHH", "Estado": "Retrasado", "SLA": "Vencido", "Dias": 10, "Fecha": "2026-03-03"},
]

# Función interna de filtrado para cumplir con DRY (Don't Repeat Yourself)
def aplicar_filtros(area, inicio, fin):
    filtered = MOCK_DATA
    if area and area != "Todas":
        filtered = [d for d in filtered if d["Area"] == area]
    if inicio:
        filtered = [d for d in filtered if d["Fecha"] >= inicio]
    if fin:
        filtered = [d for d in filtered if d["Fecha"] <= fin]
    return filtered

@router.get("/data")
def get_export_data(
    area: Optional[str] = Query(None),
    fecha_inicio: Optional[str] = Query(None),
    fecha_fin: Optional[str] = Query(None)
):
    # Ahora la tabla usa la función de filtrado
    registros = aplicar_filtros(area, fecha_inicio, fecha_fin)
    return {
        "total": len(registros),
        "registros": registros
    }

@router.get("/excel")
def exportar_datos_excel(
    area: Optional[str] = Query(None),
    fecha_inicio: Optional[str] = Query(None),
    fecha_fin: Optional[str] = Query(None)
):
    # FIX: Las descargas ahora también reciben y aplican los filtros
    data_filtrada = aplicar_filtros(area, fecha_inicio, fecha_fin)
    buffer = export_service.export_to_excel(data_filtrada)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=Reporte_G8.xlsx"}
    )

@router.get("/csv")
def exportar_datos_csv(
    area: Optional[str] = Query(None),
    fecha_inicio: Optional[str] = Query(None),
    fecha_fin: Optional[str] = Query(None)
):
    # FIX: Las descargas ahora también reciben y aplican los filtros
    data_filtrada = aplicar_filtros(area, fecha_inicio, fecha_fin)
    buffer = export_service.export_to_csv(data_filtrada)
    return StreamingResponse(
        buffer,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=Reporte_G8.csv"}
    )