import os
from datetime import datetime
from functools import wraps


def ensure_log_dir(filepath):
    """Создает директорию для лог-файла, если она не существует"""
    log_dir = os.path.dirname(filepath)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"Создана директория: {log_dir}")


def logger(path):
    def __logger(old_function):
        @wraps(old_function)
        def new_function(*args, **kwargs):
            # Создаем директорию для лог-файла перед записью
            ensure_log_dir(path)
            
            # Формируем строку для записи в лог
            function_name = old_function.__name__
            args_str = ', '.join([repr(arg) for arg in args])
            kwargs_str = ', '.join([f"{k}={repr(v)}" for k, v in kwargs.items()])
            all_args = ', '.join(filter(None, [args_str, kwargs_str]))
            
            # Вызываем функцию и получаем результат
            result = old_function(*args, **kwargs)
            
            # Записываем в файл
            with open(path, 'a', encoding='utf-8') as f:
                f.write(f"{datetime.now()} - вызвана функция {function_name} "
                       f"с аргументами ({all_args}) -> возвращено {repr(result)}\n")
            
            return result
        
        return new_function
    return __logger


def test_2():
    # Используем пути к файлам в директории logs
    paths = ('logs/log_1.log', 'logs/log_2.log', 'logs/log_3.log')
    
    # Создаем директорию logs, если её нет (для удаления файлов)
    ensure_log_dir('logs/placeholder.log')

    # Удаляем файлы, если они существуют (для чистоты теста)
    for path in paths:
        if os.path.exists(path):
            os.remove(path)
            print(f"Удален существующий файл: {path}")

    for path in paths:
        @logger(path)
        def hello_world():
            return 'Hello World'

        @logger(path)
        def summator(a, b=0):
            return a + b

        @logger(path)
        def div(a, b):
            return a / b

        assert 'Hello World' == hello_world(), "Функция возвращает 'Hello World'"
        result = summator(2, 2)
        assert isinstance(result, int), 'Должно вернуться целое число'
        assert result == 4, '2 + 2 = 4'
        result = div(6, 2)
        assert result == 3, '6 / 2 = 3'
        summator(4.3, b=2.2)
        
        print(f"Тесты для {path} пройдены")

    # Проверяем создание всех файлов
    for path in paths:
        assert os.path.exists(path), f'файл {path} должен существовать'

        with open(path, 'r', encoding='utf-8') as log_file:
            log_file_content = log_file.read()

        assert 'summator' in log_file_content, 'должно записаться имя функции'

        for item in (4.3, 2.2, 6.5):
            assert str(item) in log_file_content, f'{item} должен быть записан в файл'
        
        print(f"Содержимое {path} проверено")

    print("\n" + "="*50)
    print("ВСЕ ТЕСТЫ УСПЕШНО ПРОЙДЕНЫ!")
    print("="*50)
    
    # Выводим содержимое всех лог-файлов для наглядности
    print("\nСодержимое созданных лог-файлов:")
    print("-"*50)
    
    for path in paths:
        print(f"\nФайл: {path}")
        print("-"*30)
        with open(path, 'r', encoding='utf-8') as log_file:
            print(log_file.read())


def demonstrate_custom_paths():
    """Дополнительная функция для демонстрации работы с разными путями"""
    print("\n" + "="*50)
    print("ДЕМОНСТРАЦИЯ РАБОТЫ С РАЗНЫМИ ПУТЯМИ")
    print("="*50)
    
    # Пример 1: лог в корневой директории
    @logger('root_log.log')
    def root_function():
        return "Я в корневой директории"
    
    # Пример 2: лог во вложенной директории
    @logger('logs/nested/deep_log.log')
    def nested_function():
        return "Я в глубокой вложенности"
    
    # Пример 3: лог с нестандартным именем
    @logger('logs/custom/function_trace.log')
    def custom_function(x, y):
        return x * y
    
    # Вызываем функции для создания логов
    print(root_function())
    print(nested_function())
    print(custom_function(5, 7))
    
    # Проверяем создание директорий
    for log_file in ['root_log.log', 'logs/nested/deep_log.log', 'logs/custom/function_trace.log']:
        if os.path.exists(log_file):
            print(f"✓ Файл создан: {log_file}")
            
            # Показываем содержимое последней записи
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if lines:
                    print(f"  Последняя запись: {lines[-1].strip()}")


if __name__ == '__main__':
    # Запускаем основной тест
    test_2()
    
    # Запускаем дополнительную демонстрацию
    demonstrate_custom_paths()
    
    print("\n" + "="*50)
    print("ИТОГ:")
    print("="*50)
    print("✓ Директория 'logs' создана автоматически")
    print("✓ Все лог-файлы успешно созданы")
    print("✓ Вложенные директории создаются при необходимости")