"""Модуль с интерфейсом и реализацией класса игры"""

from abc import ABC, abstractmethod
from dataclasses import replace
from typing import Any

from .clicker import AbstractClicker
from .exceptions import TamagochiIsGone
from .models import Food, Medicine
from .tamagochi import AbstractTamagochi


class AbstractGame(ABC):
    """Интерфейс для логики игры"""

    @abstractmethod
    def __init__(
        self,
        tamagochi: AbstractTamagochi,
        clicker: AbstractClicker,
        all_food: list[Food],
        all_medicine: list[Medicine]
    ):
        """
        Абстрактный метод инициализации класса игры

        :param tamagochi: экземпляр тамагочи
        :param clicker: экземпляр кликера
        :param all_food: все доступные варианты еды
        :param all_medicine: все доступные варианты лекарств
        """
        raise NotImplementedError

    @abstractmethod
    def work(self) -> int:
        """
        Абстрактный метод для логики действия "работа

        :return: количество заработанных монет
        """
        raise NotImplementedError

    @abstractmethod
    def buy_food(self) -> None:
        """Абстрактный метод для покупки еды"""
        raise NotImplementedError

    @abstractmethod
    def buy_medicine(self) -> None:
        """Абстрактный метод для покупки лекарства"""
        raise NotImplementedError

    @abstractmethod
    def feed_tamagochi(self) -> None:
        """Абстрактный метод для кормления тамагочи"""
        raise NotImplementedError

    @abstractmethod
    def heal_tamagochi(self) -> None:
        """Абстрактный метод для лечения тамагочи"""
        raise NotImplementedError

    @abstractmethod
    def rest_tamagochi(self):
        """Абстрактный метод для отдыха тамагочи"""
        raise NotImplementedError

    @abstractmethod
    def play_with_tamagochi(self):
        """Абстрактный метод для игры с тамагочи"""
        raise NotImplementedError

    @abstractmethod
    def get_status(self) -> dict[str, Any]:
        """
        Абстрактный метод для получения статуса (всех характеристик) тамагочи

        :return: словарь со всеми характеристиками тамагочи
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def food(self) -> list[Food]:
        """
        Абстрактное свойство для доступа к сумке с едой

        :return: список с имеющимися (купленными) объектами еды
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def medicine(self) -> list[Medicine]:
        """
        Абстрактное свойство для доступа к сумке с лекарствами

        :return: список с имеющимися (купленными) объектами лекарств
        """
        raise NotImplementedError


class SimpleGame(AbstractGame):
    """Имплементация игровой логики"""

    def __init__(
        self,
        tamagochi: AbstractTamagochi,
        clicker: AbstractClicker,
        all_food: list[Food],
        all_medicine: list[Medicine],
    ) -> None:
        """Инициализация игры с пустыми сумками и нулевым балансом

        :param tamagochi: питомец, доступный через публичный атрибут.
        :param clicker: кликер для получения дохода.
        :param all_food: каталог продаваемой еды.
        :param all_medicine: каталог продаваемых лекарств.
        """
        self.tamagochi = tamagochi
        self._clicker = clicker
        self._all_food = all_food.copy()
        self._all_medicine = all_medicine.copy()
        self._food: list[Food] = []
        self._medicine: list[Medicine] = []
        self._coins = 0

    def work(self) -> int:
        """Выполняет тик времени, один клик и зачисляет доход.
        Обновляет состояние питомца

        :return: кол-во заработанных монет
        :raises TamagochiIsGone: если питомец мёртв или погиб в за тик.
        """
        self._check_alive()
        self.tamagochi.update()
        self._clicker.click()

        income = self._clicker.income_per_click

        self._coins += income
        return income

    def buy_food(self) -> None:
        """Выбор и покупка еды"""
        index = self._choose_item(self._all_food, 'Выберите еду:')

        # отмена или неверный выбор
        if index is None:
            return

        food = self._all_food[index]

        if self._coins < food.price:
            print('Недостаточно монет')
            return

        # добавим копию
        self._food.append(replace(food))
        self._coins -= food.price
        print(f'Куплено: {food.name}')

    def buy_medicine(self) -> None:
        """Выбор и покупка лекарства"""
        index = self._choose_item(
            self._all_medicine, 'Выберите лекарство:',
        )

        # если ничего не выбрали
        if index is None:
            return

        medicine = self._all_medicine[index]

        if self._coins < medicine.price:
            print('Недостаточно монет для покупки лекарства.')
            return

        # добавим копию
        self._medicine.append(replace(medicine, uses=0))
        self._coins -= medicine.price
        print(f'Куплено: {medicine.name}')

    def feed_tamagochi(self) -> None:
        """Выполняет тик времени.
        Покормить питомца выбранной едой и удалить ее.

        :raises TamagochiIsGone: если питомец мёртв или погиб за тик.
        """
        self._check_alive()

        if not self._food:
            print('В сумке нет еды')
            return

        index = self._choose_item(self._food, 'Выберите еду из сумки:')

        # если ничего не выбрали
        if index is None:
            return

        food = self._food[index]

        self.tamagochi.feed(food)
        self._food.pop(index)

        print(f'Питомец съел: {food.name}')
        self.tamagochi.update()

    def heal_tamagochi(self) -> None:
        """Выполняет тик времени. Применяет лекарство и удаляет его.
        При пустой сумке, отмене, неверном выборе или
        пустой упаковке тик не выполняется

        :raises TamagochiIsGone: если питомец мёртв или погиб за тик.
        """
        self._check_alive()

        if not self._medicine:
            print('В сумке нет лекарств')
            return

        index = self._choose_item(
            self._medicine, 'Выберите лекарство из сумки:',
        )

        # если ничего не выбрали
        if index is None:
            return

        medicine = self._medicine[index]

        if medicine.is_empty():
            self._medicine.pop(index)
            print('Лекарство закончилось и удалено из сумки')
            return

        self.tamagochi.heal(medicine)

        if medicine.is_empty():
            self._medicine.pop(index)

        print(f'Применено лекарство: {medicine.name}')
        self.tamagochi.update()

    def rest_tamagochi(self) -> None:
        """Выполняет тик времени. Действие отдыха питомца.

        :raises TamagochiIsGone: если питомец мёртв или погиб за тик.
        """
        self._check_alive()
        self.tamagochi.rest()
        self.tamagochi.update()

    def play_with_tamagochi(self) -> None:
        """Выполняет тик времени. Действие игры с питомцем.

        :raises TamagochiIsGone: если питомец мёртв или погиб за тик.
        """
        self._check_alive()
        self.tamagochi.play()
        self.tamagochi.update()

    def get_status(self) -> dict[str, int]:
        """Пуличить текущие характеристики питомца и баланс.

        :return: словарь питомца с характеристиками.
        """
        status = self.tamagochi.status.copy()
        status['coins'] = self._coins
        return status

    @property
    def food(self) -> list[Food]:
        """Сумка с едой.

        :return: список еды в сумке.
        """
        return self._food.copy()

    @property
    def medicine(self) -> list[Medicine]:
        """Сумка с лекарствами.

        :return: список лекарств в сумке.
        """
        return self._medicine.copy()

    def _choose_item(
        self,
        items: list[Food] | list[Medicine],
        title: str,
    ) -> int | None:
        """Показывает предметы и читает номер выбранного предмета.

        :param items: каталог или содержимое одной из сумок.
        :param title: заголовок списка предметов.
        :return: индекс или None при отмене.
        """
        print(title or 'Выберите предмет')

        if not items:
            print('Список пуст')
            return None

        # отобразим список
        for number, item in enumerate(items, start=1):
            print(f'{number}. {item}')

        try:
            number = int(input('Номер предмета (0 — отмена): ').strip())
        except ValueError:
            print('Введите целое число.')
            return None

        if number == 0:
            return None
        if not 1 <= number <= len(items):
            print('Предмета с таким номером нет.')
            return None
        return number - 1

    def _check_alive(self) -> None:
        """Проверяет здоровье питомца.

        :raises TamagochiIsGone: если питомец мёртв.
        """
        if not self.tamagochi.is_alive():
            raise TamagochiIsGone('У питомца закончилось здоровье')
