import os
from datetime import datetime
from functools import wraps


def ensure_log_dir(filepath):
    """Создает директорию для лог-файла, если она не существует"""
    log_dir = os.path.dirname(filepath)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"Создана директория: {log_dir}")


def logger(old_function):
    @wraps(old_function)
    def new_function(*args, **kwargs):
        # Путь к лог-файлу в директории logs
        log_path = 'logs/main.log'
        
        # Создаем директорию logs, если её нет
        ensure_log_dir(log_path)
        
        # Формируем строку для записи в лог
        function_name = old_function.__name__
        args_str = ', '.join([repr(arg) for arg in args])
        kwargs_str = ', '.join([f"{k}={repr(v)}" for k, v in kwargs.items()])
        all_args = ', '.join(filter(None, [args_str, kwargs_str]))
        
        # Вызываем функцию и получаем результат
        result = old_function(*args, **kwargs)
        
        # Записываем в файл
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(f"{datetime.now()} - вызвана функция {function_name} "
                   f"с аргументами ({all_args}) -> возвращено {repr(result)}\n")
        
        return result
    
    return new_function


def test_1():
    # Используем путь к файлу в директории logs
    path = 'logs/main.log'
    
    # Удаляем файл, если он существует (для чистоты теста)
    if os.path.exists(path):
        os.remove(path)
    
    # Также удаляем директорию, если она пуста (опционально)
    log_dir = os.path.dirname(path)
    if os.path.exists(log_dir) and not os.listdir(log_dir):
        os.rmdir(log_dir)
        print(f"Удалена пустая директория: {log_dir}")

    @logger
    def hello_world():
        return 'Hello World'

    @logger
    def summator(a, b=0):
        return a + b

    @logger
    def div(a, b):
        return a / b

    assert 'Hello World' == hello_world(), "Функция возвращает 'Hello World'"
    result = summator(2, 2)
    assert isinstance(result, int), 'Должно вернуться целое число'
    assert result == 4, '2 + 2 = 4'
    result = div(6, 2)
    assert result == 3, '6 / 2 = 3'
    
    assert os.path.exists(path), f'файл {path} должен существовать'

    summator(4.3, b=2.2)
    summator(a=0, b=0)

    with open(path, encoding='utf-8') as log_file:
        log_file_content = log_file.read()

    assert 'summator' in log_file_content, 'должно записаться имя функции'
    for item in (4.3, 2.2, 6.5):
        assert str(item) in log_file_content, f'{item} должен быть записан в файл'
    
    print("Все тесты успешно пройдены!")
    print(f"Лог-файл создан: {path}")
    print("Содержимое лог-файла:")
    print(log_file_content)


if __name__ == '__main__':
    test_1()