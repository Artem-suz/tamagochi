"""Модуль с интерфейсом и реализацией кликера"""

from abc import ABC, abstractmethod
from random import randint


class AbstractClicker(ABC):
    """Интерфейс для кликера"""

    @abstractmethod
    def __init__(self) -> None:
        """Абстрактный метод инициализации"""
        raise NotImplementedError

    @abstractmethod
    def click(self) -> None:
        """Абстрактный метод клика для накапливания монет"""
        raise NotImplementedError

    @property
    @abstractmethod
    def income_per_click(self) -> int:
        """Абстрактное свойство для доступа к количеству монет за клик"""
        raise NotImplementedError


class SimpleRandomClicker(AbstractClicker):
    """Кликер со случайным доходом в заданном диапазоне"""

    def __init__(self, min_income: int, max_income: int) -> None:
        """Инициализация диапазона и счётчика кликов

        :param min_income: мин доход за клик, не меньше нуля.
        :param max_income: макс доход за клик включительно.
        :raises ValueError: если границы отрицательны или перепутаны.
        """
        if min_income < 0 or max_income < min_income:
            raise ValueError('Ошибка диапазона')

        self._min_income = min_income
        self._max_income = max_income
        self._clicks = 0

    def click(self) -> None:
        """Регистрация клика"""
        self._clicks += 1

    @property
    def income_per_click(self) -> int:
        """Вернет случайный доход в диапазоне

        :return: целое число
        """
        return randint(self._min_income, self._max_income)
