"""Модуль с интерфейсом и реализациями класса тамагочи"""

from abc import ABC, abstractmethod
from random import random

from .exceptions import TamagochiIsGone
from .models import Food, Medicine


class AbstractTamagochi(ABC):
    """Интерфейс логики тамагочи"""

    @abstractmethod
    def feed(self, food: Food) -> None:
        """
        Абстрактный метод для кормления тамагочи

        :param food: объект еды для кормления
        """
        raise NotImplementedError

    @abstractmethod
    def play(self) -> None:
        """Абстрактный метод для игры с тамагочи"""
        raise NotImplementedError

    @abstractmethod
    def rest(self) -> None:
        """Абстрактный метод для отдыха тамагочи"""
        raise NotImplementedError

    @abstractmethod
    def heal(self, medicine: Medicine) -> None:
        """
        Абстрактный метод для лечения тамагочи

        :param medicine: лекарство для лечения
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def status(self) -> dict[str, int]:
        """
        Абстрактное свойство для доступа ко всем состояниям тамагочи

        :return: словарь со всеми состояниями тамагочи
        """
        raise NotImplementedError

    @abstractmethod
    def is_alive(self) -> bool:
        """
        Абстрактный метод для проверки жив ли тамагочи

        :return: True если жив, иначе False
        """
        raise NotImplementedError

    @abstractmethod
    def is_sick(self) -> bool:
        """
        Абстрактный метод для проверки, не заболел ли тамагочи

        :return: True если тамагочи болеет, иначе False
        """
        raise NotImplementedError

    @abstractmethod
    def update(self) -> None:
        """
        Абстрактный метод для обновления состояний тамагочи.
        Должен использоваться после каждого взаимодействия с тамагочи
        """
        raise NotImplementedError


class SimpleTamagochi(AbstractTamagochi):
    """Реализация тамагочи"""

    def __init__(self) -> None:
        """Инициализация стартовых характеристик питомца"""
        self._hunger = 20
        self._hp = 100
        self._energy = 100
        self._fatigue = 0
        self._sick = False
        self._happiness = 80

    def feed(self, food: Food) -> None:
        """Уменьшает голод и расходует энергию

        :param food: еда.
        :raises TamagochiIsGone: если питомец мёртв.
        """
        self._check_alive()
        self._hunger = max(0, self._hunger - food.satiety)
        self._energy = max(0, self._energy - 5)

    def play(self) -> None:
        """Повышает счастье, голод и усталость.
        Расходует энергию

        :raises TamagochiIsGone: если питомец мёртв.
        """
        self._check_alive()
        self._happiness = min(100, self._happiness + 20)
        self._energy = max(0, self._energy - 10)
        self._fatigue = min(100, self._fatigue + 5)
        self._hunger = min(100, self._hunger + 5)

    def rest(self) -> None:
        """Восстанавливает энергию, снижает усталость.
        При болезни эффекты слабее.

        :raises TamagochiIsGone: если питомец мёртв.
        """
        self._check_alive()
        recovery = 10 if self.is_sick() else 20
        self._energy = min(100, self._energy + recovery)
        self._fatigue = max(0, self._fatigue - recovery)

    def heal(self, medicine: Medicine) -> None:
        """Восстанавить здоровье, снять эффект болезни и израсходовать дозу.
        Пустое лекарство не применяется

        :param medicine: лекарство.
        :raises TamagochiIsGone: если питомец мёртв.
        """
        self._check_alive()

        if medicine.is_empty():
            return

        self._hp = min(100, self._hp + medicine.heal_hp)
        self._sick = False
        medicine.uses += 1

    def update(self) -> None:
        """Обновление состояния питомца.
        Выполняет тик времени: снижение характеристик и урон

        :raises TamagochiIsGone: если питомец мёртв.
        """
        self._check_alive()
        self._hunger = min(100, self._hunger + 2)
        self._energy = max(0, self._energy - 2)
        self._fatigue = min(100, self._fatigue + 2)
        self._happiness = max(0, self._happiness - 3)

        # накапливаем факторы риска болезни
        illness_chance = 0.0
        if self._hunger >= 70 or self._fatigue >= 70:
            illness_chance += 0.2
        if self._happiness < 30:
            illness_chance += 0.2

        if (
            not self.is_sick()
            and illness_chance > 0
            and random() < illness_chance
        ):
            self._sick = True

        damage = 0
        if self.is_sick():
            damage += 8
        if self._hunger >= 90:
            damage += 10
        if self._energy == 0:
            damage += 5

        self._hp = max(0, self._hp - damage)
        self._check_alive()

    @property
    def status(self) -> dict[str, int]:
        """Текущие характеристики питомца

        :return: голод, здоровье, энергия, усталость, счастье и флаг болезни.
        """
        return {
            'hunger': self._hunger,
            'hp': self._hp,
            'energy': self._energy,
            'fatigue': self._fatigue,
            'happiness': self._happiness,
            'is_sick': self.is_sick()
        }

    def is_alive(self) -> bool:
        """Проверка, жизней питомца"""
        return self._hp > 0

    def is_sick(self) -> bool:
        """Проверка наличия болезни"""
        return self._sick

    def _check_alive(self) -> None:
        """Если питомец умер -> прерывает действие

        :raises TamagochiIsGone: если hp <= 0.
        """
        if not self.is_alive():
            raise TamagochiIsGone('Питомец умер')
