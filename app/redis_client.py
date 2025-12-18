"""
Настройка клиента Redis и управление подключениями.
"""
import redis
import os
from typing import Optional


class RedisClient:
    """
    Клиентская оболочка Redis типа Singleton для управления соединениями.
    Предоставляет методы для операций CRUD с сопоставлением телефонных номеров и адресов.
    """
    _instance: Optional['RedisClient'] = None
    _client: Optional[redis.Redis] = None

    def __new__(cls):
        """Использование шаблона Singleton для обеспечения единственного подключения к Redis."""
        if cls._instance is None:
            cls._instance = super(RedisClient, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """Инициализировать соединение с Redis, если оно еще не установлено."""
        if self._client is None:
            self._connect()

    def _connect(self):
        """
        Устанавливает соединение с сервером Redis.
        Считывает конфигурацию из переменных окружения с разумными значениями по умолчанию.
        """
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", "6379"))
        redis_db = int(os.getenv("REDIS_DB", "0"))
        redis_password = os.getenv("REDIS_PASSWORD", None)

        self._client = redis.Redis(
            host=redis_host,
            port=redis_port,
            db=redis_db,
            password=redis_password,
            decode_responses=True,  # Автоматическое преобразование байтов в строки.
            socket_connect_timeout=5,
            socket_timeout=5
        )

        # Проверка соединение с Redis.
        try:
            self._client.ping()
        except redis.ConnectionError as e:
            raise ConnectionError(f"Failed to connect to Redis: {e}")

    @property
    def client(self) -> redis.Redis:
        """Получение экземпляра клиента Redis."""
        if self._client is None:
            self._connect()
        return self._client

    def get_address(self, phone: str) -> Optional[str]:
        """
        Получает адрес для заданного номера телефона.

        Аргументы:

            phone: Номер телефона для поиска

        Возвращает:
            Строку адреса, если найден, в противном случае — None
        """
        return self.client.get(f"phone:{phone}")

    def set_address(self, phone: str, address: str) -> bool:
        """
        Сохранение или обновление сопоставления номера телефона и адреса.

        Аргументы:

            phone: Номер телефона (используется в качестве ключа)

            dress: Адрес для сохранения

        Возвращает:
            True в случае успеха
        """
        return self.client.set(f"phone:{phone}", address)

    def delete_address(self, phone: str) -> bool:
        """
        Удалить сопоставление телефона и адреса.

        Аргументы:

            phone: Номер телефона для удаления

        Возвращает:
            True, если ключ существовал и был удален, False, если ключ не существовал
        """
        deleted = self.client.delete(f"phone:{phone}")
        return deleted > 0

    def exists(self, phone: str) -> bool:
        """
        Проверяет, существует ли номер телефона в базе данных.

        Аргументы:

            phone: Номер телефона для проверки

        Возвращает:
            True, если номер телефона существует, False в противном случае
        """
        return self.client.exists(f"phone:{phone}") > 0

