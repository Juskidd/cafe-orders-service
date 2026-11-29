from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .dependencies import ServiceDep, SettingsDep
from .exceptions import OrderAlreadyCompletedError, OrderNotFoundError
from .routers import orders
from .schemas import ServiceInfo

app = FastAPI(
    title="Учёт заказов кофейни",
    description="Бариста может создать заказ, изменить его статус и посмотреть очередь.",
    version="1.0.0",
)
app.include_router(orders.router)


@app.get("/", tags=["Сервис"], summary="Приветствие")
def welcome(settings: SettingsDep) -> dict[str, str]:
    return {"message": f"Добро пожаловать! {settings.app_name}"}


@app.get(
    "/info", tags=["Сервис"], summary="Информация о сервисе", response_model=ServiceInfo
)
def info(settings: SettingsDep, service: ServiceDep) -> ServiceInfo:
    return ServiceInfo(app_name=settings.app_name, order_count=service.count_orders())


@app.exception_handler(OrderNotFoundError)
def not_found(_request: Request, error: OrderNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(error)})


@app.exception_handler(OrderAlreadyCompletedError)
def completed_order(
    _request: Request, error: OrderAlreadyCompletedError
) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(error)})
