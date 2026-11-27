import os
import subprocess
from time import monotonic

from game.clicker import SimpleRandomClicker
from game.constants import BAGS_FIELDS, MENU_ACTIONS, STATUS_FIELDS
from game.exceptions import TamagochiIsGone
from game.game import SimpleGame
from game.models import Food, Medicine
from game.tamagochi import SimpleTamagochi


def clear_screen() -> None:
    """Очистка экрана

    :raises OSError: если команду очистки невозможно запустить.
    """
    # Windows
    if os.name == 'nt':
        subprocess.run(['cmd', '/c', 'cls'], check=False)
    # Linux/macOS
    else:
        subprocess.run(['clear'], check=False)


def main() -> None:
    """Инициализация и запуск основоного цикла игры

        Игровая сессия ограничена в 10 мин

    :raises EOFError: если поток пользовательского ввода закрыт.
    :raises KeyboardInterrupt: если пользователь прерывает выполнение.
    :raises OSError: если команду очистки невозможно запустить.
    """
    all_food = [
        Food(name='Бургер', satiety=20, price=40),
        Food(name='Салат', satiety=10, price=20),
        Food(name='Яблоко', satiety=10, price=15)
    ]

    all_medicine = [
        Medicine(name='Ибупрофен', price=30, heal_hp=20, number_of_uses=2)
    ]

    tamagochi = SimpleTamagochi()
    clicker = SimpleRandomClicker(10, 20)
    game = SimpleGame(
        tamagochi,
        clicker,
        all_food=all_food,
        all_medicine=all_medicine
    )

    print("Добро пожаловать в Тамагочи-кликер!")
    output = ''

    # ограничение игровой сессии - 10мин
    session_deadline = monotonic() + 10 * 60

    while True:
        try:
            if monotonic() >= session_deadline:
                print('Сессия завершена, вы победили!')
                break

            print(output)

            # лог сумок
            for title, key in BAGS_FIELDS:
                print(f'{title}: {getattr(game, key)}')

            status = game.get_status()

            # лог статусов питомца
            print('\nСтатус:')
            for label, key in STATUS_FIELDS:
                print(f'  {label}: {status[key]}')
            print()

            if game.tamagochi.is_sick():
                print("=======Тамагочи болеет======")
                print("=======Отдых действует менее эффективно=======")
                print()

            # меню действий
            for action in MENU_ACTIONS:
                print(action)
            print()

            selected_action = input("Выберите действие: ")

            if monotonic() >= session_deadline:
                print('Сессия завершена, вы победили!')
                break

            clear_screen()
            output = ''

            match selected_action:
                case "1":
                    income = game.work()
                    output = f'Вы заработали {income} монет'
                case "2":
                    game.buy_food()
                case "3":
                    game.buy_medicine()
                case "4":
                    game.feed_tamagochi()
                case "5":
                    game.heal_tamagochi()
                case "6":
                    game.play_with_tamagochi()
                    output = 'Вы поиграли с питомцем'
                case "7":
                    game.rest_tamagochi()
                    output = 'Питомец отдохнул'
                case "0":
                    break
                case _:
                    output = "Неверная команда"

        except TamagochiIsGone:
            print('Игра окончена')
            break


if __name__ == "__main__":
    main()
