"""
Точка входа в приложение FastAPI.
Определяет все конечные точки REST API для управления телефонными адресами.
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from app.models import PhoneAddressCreate, PhoneAddressUpdate, PhoneAddressResponse
from app.service import PhoneAddressService

# Инициализация приложения FastAPI
app = FastAPI(
    title="Сервис сопоставления телефонных адресов",
    description="Микросервис для управления сопоставлением телефонных номеров с адресами с использованием Redis.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Инициализация сервисного уровня
service = PhoneAddressService()


@app.get("/")
async def root():
    """Корневая конечная точка, предоставляющая информацию об услуге."""
    return {
        "service": "Сервис сопоставления телефонных адресов",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get(
    "/phones/{phone}",
    response_model=PhoneAddressResponse,
    status_code=status.HTTP_200_OK,
    summary="Получить адрес по номеру телефона",
    description="Получает сохраненный адрес, связанный с указанным номером телефона. "
                "Возвращает 200, если номер телефона найден, и 404, если номер телефона отсутствует в базе данных."
)
async def get_address(phone: str):
    """
    Конечная точка 1: Просмотр данных

    Назначение: Получение сохраненного адреса по номеру телефона.
    Используется для быстрой проверки доступности данных и получения адреса клиента.

    Аргументы:
        phone: Номер телефона для поиска

    Возвращает:
        PhoneAddressResponse с номером телефона и адресом (HTTP 200)

    Вызывает исключение:
        HTTPException 404: Если номер телефона не найден
    """
    address = service.get_address(phone)
    
    if address is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Phone number '{phone}' not found in database"
        )
    
    return PhoneAddressResponse(phone=phone, address=address)


@app.post(
    "/phones",
    response_model=PhoneAddressResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создайте новое сопоставление телефона и адреса.",
    description="Регистрирует новую пару 'телефон-адрес' в системе. "
                "Возвращает 201, если создано успешно, и 409, если телефон уже существует."
)
async def create_mapping(data: PhoneAddressCreate):
    """
    Конечная точка 2: Создание новой записи

    Назначение: Регистрация новой пары телефон-адрес в системе.
    Используется, когда клиент впервые запрашивает адрес или регистрирует нового пользователя.

    Аргументы:
        data: PhoneAddressCreate, содержащий номер телефона и адрес

    Возвращает:
        PhoneAddressResponse с созданным сопоставлением (HTTP 201)

    Вызывает исключение:
        HTTPException 409: Если номер телефона уже существует
    """
    success, already_exists = service.create_mapping(data.phone, data.address)
    
    if already_exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Phone number '{data.phone}' already exists in database"
        )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Не удалось создать сопоставление телефонного адреса."
        )
    
    return PhoneAddressResponse(phone=data.phone, address=data.address)


@app.put(
    "/phones/{phone}",
    response_model=PhoneAddressResponse,
    status_code=status.HTTP_200_OK,
    summary="Обновить существующее сопоставление телефонного адреса.",
    description="Обновляет адрес для указанного номера телефона. "
                "Возвращает 200 в случае успешного обновления и 404 в случае, если номер телефона не найден."
)
async def update_address(phone: str, data: PhoneAddressUpdate):
    """
    Конечная точка 3: Обновление существующей записи

    Назначение: Обновление адреса клиента.
    Используется, когда клиент переехал или изменил адрес доставки.

    Аргументы:
        phone: Номер телефона для обновления
        data: PhoneAddressUpdate, содержащий новый адрес

    Возвращает:
        PhoneAddressResponse с обновленным сопоставлением (HTTP 200)

    Вызывает:
        HTTPException 404: Если номер телефона не найден
    """
    success = service.update_address(phone, data.address)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Phone number '{phone}' not found in database"
        )
    
    return PhoneAddressResponse(phone=phone, address=data.address)


@app.delete(
    "/phones/{phone}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить сопоставление телефонного адреса",
    description="Удаляет запись о телефонном адресе из системы. "
                "Возвращает 204, если удаление прошло успешно, и 404, если номер телефона не найден."
)
async def delete_mapping(phone: str):
    """
    Конечная точка 4: Удаление записи (необязательно)

    Назначение: Удаление устаревших или ошибочных данных из системы.

    Аргументы:
        phone: Номер телефона для удаления

    Возвращает:
        HTTP 204 No Content, если удаление прошло успешно

    Вызывает исключение:
        HTTPException 404: Если номер телефона не найден
    """
    success = service.delete_mapping(phone)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Phone number '{phone}' not found in database"
        )
    
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)


@app.get("/health")
async def health_check():
    """Конечная точка проверки работоспособности для мониторинга и оркестрации контейнеров."""
    try:
        # Проверка соединение с Redis.
        service.redis_client.client.ping()
        return {
            "status": "healthy",
            "redis": "connected"
        }
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "redis": "disconnected",
                "error": str(e)
            }
        )

