from fastapi import APIRouter, HTTPException, Path, Query, status
from typing import List, Optional
from . import schemas, services

router = APIRouter(prefix="/clientes", tags=["Clientes"])


# ------------------------------------------------------------------
# ALTA DE CLIENTE
# Método: POST | Endpoint: /clientes | Estado: 201 Created
# ------------------------------------------------------------------
@router.post(
    "/", response_model=schemas.ClienteRead, status_code=status.HTTP_201_CREATED
)
def alta_cliente(cliente: schemas.ClienteCreate):
    nuevo = services.crear(cliente)
    if nuevo is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un cliente con el email '{cliente.email}'",
        )
    return nuevo


# ------------------------------------------------------------------
# LISTAR CLIENTES con filtros avanzados
# Método: GET | Endpoint: /clientes | Estado: 200 OK
# ------------------------------------------------------------------
@router.get(
    "/", response_model=List[schemas.ClienteRead], status_code=status.HTTP_200_OK
)
def listar_clientes(
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    limit: int = Query(10, le=50, description="Cantidad máxima de resultados"),
    nombre: Optional[str] = Query(None, description="Filtrar por nombre (parcial)"),
    activo: Optional[bool] = Query(None, description="Filtrar por estado activo/inactivo"),
):
    return services.obtener_todos(skip, limit, nombre, activo)


# ------------------------------------------------------------------
# DETALLE DE CLIENTE
# Método: GET | Endpoint: /clientes/{id} | Estado: 200 OK
# ------------------------------------------------------------------
@router.get(
    "/{id}", response_model=schemas.ClienteRead, status_code=status.HTTP_200_OK
)
def detalle_cliente(id: int = Path(..., gt=0)):
    cliente = services.obtener_por_id(id)
    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado"
        )
    return cliente


# ------------------------------------------------------------------
# ACTUALIZACIÓN TOTAL
# Método: PUT | Endpoint: /clientes/{id} | Estado: 200 OK
# ------------------------------------------------------------------
@router.put(
    "/{id}", response_model=schemas.ClienteRead, status_code=status.HTTP_200_OK
)
def actualizar_cliente(cliente: schemas.ClienteCreate, id: int = Path(..., gt=0)):
    resultado = services.actualizar_total(id, cliente)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado"
        )
    if resultado is False:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El email '{cliente.email}' ya pertenece a otro cliente",
        )
    return resultado


# ------------------------------------------------------------------
# BORRADO LÓGICO
# Método: PUT | Endpoint: /clientes/{id}/desactivar | Estado: 200 OK
# ------------------------------------------------------------------
@router.put(
    "/{id}/desactivar",
    response_model=schemas.ClienteRead,
    status_code=status.HTTP_200_OK,
)
def borrado_logico(id: int = Path(..., gt=0)):
    desactivado = services.desactivar(id)
    if not desactivado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado"
        )
    return desactivado


# ------------------------------------------------------------------
# ESTADO DE CRÉDITO (Lógica de negocio)
# Método: GET | Endpoint: /clientes/{id}/credito | Estado: 200 OK
# ------------------------------------------------------------------
@router.get(
    "/{id}/credito",
    response_model=schemas.ClienteCreditoResponse,
    status_code=status.HTTP_200_OK,
)
def estado_credito(id: int = Path(..., gt=0)):
    resultado = services.obtener_estado_credito(id)
    if not resultado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado"
        )
    return resultado
