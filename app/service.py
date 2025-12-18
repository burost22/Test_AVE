"""
Слой бизнес-логики для операций с телефонными адресами.
Разделяет бизнес-логику от конечных точек API для повышения удобства сопровождения.
"""
from typing import Optional
from app.redis_client import RedisClient


class PhoneAddressService:
    """
    Сервисный класс, обрабатывающий бизнес-логику сопоставления телефонных номеров и адресов.
    Выступает в качестве уровня абстракции между конечными точками API и доступом к данным.
    """

    def __init__(self):
        """Initialize service with Redis client."""
        self.redis_client = RedisClient()

    def get_address(self, phone: str) -> Optional[str]:
        """
        Получение адреса по номеру телефона.

        Аргументы:

            phone: Номер телефона для поиска

        Возвращает:
            Адрес, если найден, в противном случае — нет
        """
        return self.redis_client.get_address(phone)

    def create_mapping(self, phone: str, address: str) -> tuple[bool, bool]:
        """
        Создание нового сопоставления телефона и адреса.

        Аргументы:

            phone: Номер телефона
            address: Адрес для сопоставления с телефоном

        Возвращает:
            Кортеж (success: bool, already_exists: bool)

            - (True, False): Успешно создано

            - (False, True): Телефон уже существует

            - (False, False): Создание не удалось
        """
        if self.redis_client.exists(phone):
            return (False, True)
        
        success = self.redis_client.set_address(phone, address)
        return (success, False)

    def update_address(self, phone: str, address: str) -> bool:
        """
        Обновление адреса для существующего номера телефона.

        Аргументы:

            phone: Номер телефона для обновления
            address: Новый адрес

        Возвращает:
            True, если номер телефона существовал и был обновлен, False, если номер телефона не найден
        """
        if not self.redis_client.exists(phone):
            return False
        
        return self.redis_client.set_address(phone, address)

    def delete_mapping(self, phone: str) -> bool:
        """
        Удалиение сопоставления телефонного адреса.

        Аргументы:

            phone: Номер телефона для удаления

        Возвращает:
            True, если телефон существовал и был удален, False, если телефон не найден
        """
        return self.redis_client.delete_address(phone)

