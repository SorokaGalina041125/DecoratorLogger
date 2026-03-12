"""
task_3_habr_logger.py - Применение кастомного логгера к проекту HabrKeywordFinder.

Этот файл демонстрирует использование параметризованного декоратора @logger
из предыдущих заданий для логирования работы веб-скрапера Habr.
"""

import json
import time
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set
from urllib.parse import urljoin
from functools import wraps

# ====================== ВАШ КАСТОМНЫЙ ДЕКОРАТОР LOGGER ======================
def ensure_log_dir(filepath):
    """Создает директорию для лог-файла, если она не существует."""
    log_dir = os.path.dirname(filepath)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"[LOG] Создана директория: {log_dir}")

def logger(path):
    """
    Параметризованный декоратор для логирования вызовов функций.
    Записывает в файл по пути `path` время вызова, имя функции,
    аргументы и информацию о возвращаемом значении.
    """
    def __logger(old_function):
        @wraps(old_function)
        def new_function(*args, **kwargs):
            ensure_log_dir(path)

            function_name = old_function.__name__
            args_str = ', '.join([repr(arg) for arg in args])
            kwargs_str = ', '.join([f"{k}={repr(v)}" for k, v in kwargs.items()])
            all_args = ', '.join(filter(None, [args_str, kwargs_str]))

            start_time = datetime.now()
            result = old_function(*args, **kwargs)
            end_time = datetime.now()

            execution_time = (end_time - start_time).total_seconds()

            # Формируем информацию о результате
            result_info = f"тип: {type(result).__name__}"
            if hasattr(result, '__len__'):
                result_info += f", длина: {len(result)}"
            else:
                result_info += f", значение: {repr(result)}"

            with open(path, 'a', encoding='utf-8') as f:
                f.write(f"{end_time} | Функция: {function_name} | "
                       f"Аргументы: ({all_args}) | "
                       f"Время: {execution_time:.3f} сек | "
                       f"Результат ({result_info})\n")
            return result
        return new_function
    return __logger
# ====================== КОНЕЦ ДЕКОРАТОРА ======================


# ====================== ИМПОРТЫ БИБЛИОТЕК ДЛЯ ПАРСИНГА ======================
# Эти библиотеки нужны для работы парсера, но не для декоратора.
# Убедитесь, что они установлены: pip install requests-html beautifulsoup4 fake-useragent lxml
from requests_html import HTMLSession
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

# ====================== НАСТРОЙКИ ЛОГГЕРА ======================
# Определяем пути для лог-файлов прямо здесь
LOG_DIR = 'logs'
MAIN_PARSER_LOG = os.path.join(LOG_DIR, 'habr_parser_main.log')
ARTICLE_FETCH_LOG = os.path.join(LOG_DIR, 'habr_article_fetch.log')
KEYWORD_CHECK_LOG = os.path.join(LOG_DIR, 'habr_keyword_check.log')

# ====================== ОТКЛЮЧЕНИЕ CHROMIUM ======================
os.environ['PYPPETEER_SKIP_CHROMIUM_DOWNLOAD'] = '1'
DISABLE_RENDER = True

# ====================== КОНФИГУРАЦИЯ (как в оригинале) ======================
class Config:
    """Конфигурация проекта (без изменений)"""
    BASE_URL = 'https://habr.com'
    ARTICLES_URL = urljoin(BASE_URL, '/ru/articles/')
    KEYWORDS: Set[str] = {
        'дизайн', 'design', 'фото', 'photo', 'web', 'веб',
        'python', 'питон', 'javascript', 'js', 'ai', 'ии',
        'data science', 'backend', 'бэкенд'
    }
    DELAY = 1.5
    TIMEOUT = 30
    MAX_ARTICLES = 15
    SELECTORS = {
        'article': 'article.tm-articles-list__item',
        'title_link': 'h2 a.tm-title__link',
        'date': 'time',
        'full_text': ['div.tm-article-body', 'div.article__body']
    }


class HabrDeepSearch:
    """
    Класс для поиска статей на Хабре, методы которого декорированы для логирования.
    """

    def __init__(self):
        """Инициализация поисковика."""
        self.session = HTMLSession()
        self.ua = UserAgent()
        self.results: List[Dict] = []
        self.stats = {
            'articles_processed': 0,
            'preview_matches': 0,
            'full_text_matches': 0,
            'errors': 0
        }
        Path("results").mkdir(exist_ok=True)

    # --- ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ (без логирования) ---
    def _get_headers(self) -> Dict:
        """Генерирует случайный User-Agent."""
        return {'User-Agent': self.ua.random}

    def _extract_date(self, date_element) -> str:
        """Извлекает дату (без изменений)."""
        try:
            if date_element:
                datetime_str = date_element.attrs.get('datetime', '')
                if datetime_str:
                    return datetime_str[:10]
                date_text = date_element.text.strip()
                if date_text:
                    return date_text
        except Exception:
            pass
        return datetime.now().strftime('%Y-%m-%d')

    def _print_article_result(self, article: Dict):
        """Красивый вывод статьи (без изменений)."""
        print("\n" + "✅" * 40)
        print(f"📅 ДАТА:      {article['date']}")
        print(f"📌 ЗАГОЛОВОК: {article['title']}")
        print(f"🔗 ССЫЛКА:    {article['link']}")
        print(f"🔑 PREVIEW:   {', '.join(article['preview_keywords'])}")
        print(f"📖 ПОЛНЫЙ:    {', '.join(article['full_text_keywords'])}")
        print("✅" * 40)

    # --- ОСНОВНЫЕ МЕТОДЫ С ДЕКОРАТОРАМИ ---

    @logger(KEYWORD_CHECK_LOG)
    def _check_keywords(self, text: str) -> Set[str]:
        """
        Проверяет наличие ключевых слов в тексте.
        Теперь каждый вызов этой функции логируется.
        """
        if not text:
            return set()
        text_lower = text.lower()
        found = set()
        for keyword in Config.KEYWORDS:
            if keyword.lower() in text_lower:
                found.add(keyword)
        return found

    @logger(ARTICLE_FETCH_LOG)
    def get_article_full_text(self, article_url: str) -> str:
        """
        Получает полный текст статьи.
        Логируется каждый запрос к статье.
        """
        try:
            time.sleep(Config.DELAY)
            # Используем logger.info, чтобы дублировать в консоль (как в оригинале)
            print(f"📥 Загрузка полного текста: {article_url}")

            response = self.session.get(
                article_url,
                headers=self._get_headers(),
                timeout=Config.TIMEOUT
            )

            soup = BeautifulSoup(response.html.html, 'lxml')
            article_body = None
            for selector in Config.SELECTORS['full_text']:
                article_body = soup.select_one(selector)
                if article_body:
                    break

            if article_body:
                text = article_body.get_text(separator=' ', strip=True)
                return ' '.join(text.split())
            return ""
        except Exception as e:
            self.stats['errors'] += 1
            # Ошибка тоже будет записана в лог декоратором, но пробросим её дальше
            raise e

    @logger(MAIN_PARSER_LOG)
    def find_articles(self) -> List[Dict]:
        """
        Основной метод поиска статей. Логирует весь процесс парсинга главной страницы.
        """
        print("=" * 60)
        print("🔍 HABRDEEPSEARCH - ПОИСК СТАТЕЙ ПО КЛЮЧЕВЫМ СЛОВАМ (С ЛОГГИРОВАНИЕМ)")
        print("=" * 60)

        try:
            response = self.session.get(
                Config.ARTICLES_URL,
                headers=self._get_headers(),
                timeout=Config.TIMEOUT
            )

            articles = response.html.find(Config.SELECTORS['article'])
            print(f"✅ Найдено статей на странице: {len(articles)}")
            articles = articles[:Config.MAX_ARTICLES]
            print(f"📊 Будет обработано: {len(articles)} статей")

            for idx, article in enumerate(articles, 1):
                self.stats['articles_processed'] += 1
                print(f"\n[{idx}/{len(articles)}] Обработка статьи...")

                try:
                    # Парсинг основных данных
                    title_elem = article.find(Config.SELECTORS['title_link'], first=True)
                    if not title_elem:
                        continue

                    title = title_elem.text.strip()
                    link = title_elem.attrs.get('href', '')
                    if not link.startswith('http'):
                        link = urljoin(Config.BASE_URL, link)

                    date_elem = article.find(Config.SELECTORS['date'], first=True)
                    date = self._extract_date(date_elem)

                    preview_text = article.text
                    preview_keywords = self._check_keywords(preview_text)

                    if preview_keywords:
                        self.stats['preview_matches'] += 1
                        print(f"✨ Найдены ключевые слова в preview: {', '.join(preview_keywords)}")

                        full_text = self.get_article_full_text(link)

                        if full_text:
                            full_text_keywords = self._check_keywords(full_text)

                            if full_text_keywords:
                                self.stats['full_text_matches'] += 1
                                result = {
                                    'date': date,
                                    'title': title,
                                    'link': link,
                                    'preview_keywords': sorted(list(preview_keywords)),
                                    'full_text_keywords': sorted(list(full_text_keywords)),
                                    'found_in_full_text': True
                                }
                                self.results.append(result)
                                self._print_article_result(result)
                            else:
                                print("⚠️ В полном тексте ключевые слова не подтвердились")
                        else:
                            print("⚠️ Не удалось получить полный текст статьи")
                    else:
                        print("➖ Ключевые слова в preview не найдены")

                except Exception as e:
                    print(f"Ошибка при обработке статьи: {e}")
                    self.stats['errors'] += 1
                    continue

            return self.results

        except Exception as e:
            print(f"Критическая ошибка: {e}")
            return []

    # --- МЕТОДЫ ДЛЯ СОХРАНЕНИЯ И ВЫВОДА (без логирования) ---
    def save_results(self, filename: str = "results/search_results.json"):
        """Сохраняет результаты (без изменений)."""
        try:
            output = {
                'search_info': {
                    'timestamp': datetime.now().isoformat(),
                    'keywords': sorted(list(Config.KEYWORDS)),
                    'stats': self.stats,
                    'log_files': {
                        'main': MAIN_PARSER_LOG,
                        'article': ARTICLE_FETCH_LOG,
                        'keywords': KEYWORD_CHECK_LOG
                    }
                },
                'articles': self.results
            }
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(output, f, ensure_ascii=False, indent=2)
            print(f"💾 Результаты сохранены в {filename}")
        except Exception as e:
            print(f"Ошибка сохранения: {e}")

    def print_summary(self):
        """Выводит итоги (без изменений)."""
        print("\n" + "=" * 60)
        print("📊 ИТОГОВАЯ СТАТИСТИКА")
        print("=" * 60)
        print(f"📑 Обработано статей: {self.stats['articles_processed']}")
        print(f"✨ Preview совпадения: {self.stats['preview_matches']}")
        print(f"✅ Полный текст: {self.stats['full_text_matches']}")
        print(f"❌ Ошибок: {self.stats['errors']}")
        print(f"📋 Результатов: {len(self.results)}")
        print("=" * 60)


def main():
    """Главная функция."""
    print("\n" + "🚀" * 30)
    print("🚀 ЗАПУСК HABR ПАРСЕРА С КАСТОМНЫМ ЛОГГЕРОМ")
    print("🚀" * 30 + "\n")

    # Создаем экземпляр и запускаем поиск
    searcher = HabrDeepSearch()
    start_time = time.time()

    try:
        searcher.find_articles()
        elapsed_time = time.time() - start_time

        searcher.print_summary()
        print(f"\n⏱ Время: {elapsed_time:.2f} сек")
        searcher.save_results()

        # Финальное сообщение о логах
        print("\n📁 Лог-файлы созданы в директории 'logs/':")
        print(f"   - {MAIN_PARSER_LOG} (основной парсинг)")
        print(f"   - {ARTICLE_FETCH_LOG} (загрузка статей)")
        print(f"   - {KEYWORD_CHECK_LOG} (проверка ключевых слов)")

    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()