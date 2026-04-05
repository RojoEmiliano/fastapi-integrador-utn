from typing import List, Optional
from .schemas import ClienteCreate, ClienteRead, ClienteCreditoResponse

# Base de datos simulada en memoria
db_clientes: List[ClienteRead] = [
    ClienteRead(
        id=1,
        nombre="María",
        apellido="González",
        email="maria.gonzalez@mail.com",
        telefono="+5491133445566",
        credito_maximo=15000.0,
        activo=True,
    ),
    ClienteRead(
        id=2,
        nombre="Carlos",
        apellido="López",
        email="carlos.lopez@mail.com",
        telefono="+5491144556677",
        credito_maximo=8000.0,
        activo=True,
    ),
]

# Deudas simuladas por cliente (id_cliente -> monto_deuda)
db_deudas: dict[int, float] = {1: 2500.0, 2: 0.0}

id_counter = 3


# ------------------------------------------------------------------
# ALTA
# ------------------------------------------------------------------
def crear(data: ClienteCreate) -> ClienteRead:
    global id_counter

    # Regla de negocio: el email debe ser único
    if any(c.email == data.email for c in db_clientes):
        return None  # El router lanza HTTPException 409

    nuevo = ClienteRead(id=id_counter, **data.model_dump())
    db_clientes.append(nuevo)
    db_deudas[id_counter] = 0.0
    id_counter += 1
    return nuevo


# ------------------------------------------------------------------
# LISTAR con filtros
# ------------------------------------------------------------------
def obtener_todos(
    skip: int = 0,
    limit: int = 10,
    nombre: Optional[str] = None,
    activo: Optional[bool] = None,
) -> List[ClienteRead]:
    resultado = db_clientes

    if nombre:
        resultado = [
            c for c in resultado if nombre.lower() in c.nombre.lower()
        ]
    if activo is not None:
        resultado = [c for c in resultado if c.activo == activo]

    return resultado[skip : skip + limit]


# ------------------------------------------------------------------
# DETALLE
# ------------------------------------------------------------------
def obtener_por_id(id: int) -> Optional[ClienteRead]:
    for c in db_clientes:
        if c.id == id:
            return c
    return None


# ------------------------------------------------------------------
# ACTUALIZACIÓN TOTAL
# ------------------------------------------------------------------
def actualizar_total(id: int, data: ClienteCreate) -> Optional[ClienteRead]:
    for index, c in enumerate(db_clientes):
        if c.id == id:
            # Regla de negocio: el nuevo email no puede pertenecer a otro cliente
            if any(x.email == data.email and x.id != id for x in db_clientes):
                return False  # El router lanza HTTPException 409

            actualizado = ClienteRead(id=id, **data.model_dump())
            db_clientes[index] = actualizado
            return actualizado
    return None


# ------------------------------------------------------------------
# BORRADO LÓGICO
# ------------------------------------------------------------------
def desactivar(id: int) -> Optional[ClienteRead]:
    for index, c in enumerate(db_clientes):
        if c.id == id:
            c_dict = c.model_dump()
            c_dict["activo"] = False
            actualizado = ClienteRead(**c_dict)
            db_clientes[index] = actualizado
            return actualizado
    return None


# ------------------------------------------------------------------
# REGLA DE NEGOCIO: estado de crédito
# ------------------------------------------------------------------
def obtener_estado_credito(id: int) -> Optional[ClienteCreditoResponse]:
    cliente = obtener_por_id(id)
    if not cliente:
        return None

    deuda = db_deudas.get(id, 0.0)
    disponible = cliente.credito_maximo - deuda

    # Un cliente puede operar si está activo y tiene crédito disponible
    puede_operar = cliente.activo and disponible > 0

    return ClienteCreditoResponse(
        id=cliente.id,
        nombre=cliente.nombre,
        apellido=cliente.apellido,
        credito_maximo=cliente.credito_maximo,
        credito_disponible=round(disponible, 2),
        deuda_actual=round(deuda, 2),
        puede_operar=puede_operar,
    )
