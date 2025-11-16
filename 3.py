import requests
from bs4 import BeautifulSoup
from datetime import datetime
import os

# === ДЕКОРАТОР ИЗ ЗАДАЧИ 1 ===
def logger(old_function):
    def new_function(*args, **kwargs):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        func_name = old_function.__name__
        args_str = ', '.join(repr(arg) for arg in args)
        kwargs_str = ', '.join(f"{k}={repr(v)}" for k, v in kwargs.items())
        all_args = ', '.join(filter(None, [args_str, kwargs_str]))

        result = old_function(*args, **kwargs)

        log_entry = (
            f"{now} — вызов функции {func_name} "
            f"с аргументами ({all_args})\n"
            f"Возвращаемое значение: {repr(result)}\n"
        )

        with open('main.log', 'a', encoding='utf-8') as log_file:
            log_file.write(log_entry)

        return result
    return new_function


# === ФУНКЦИЯ ДЛЯ ПАРСИНГА ОДНОЙ СТАТЬИ (С ДЕКОРАТОРОМ) ===
@logger
def parse_article(link):
    """
    Принимает URL статьи, парсит её и возвращает данные:
    (дата, заголовок, ссылка, текст, хабы)
    Если ошибка — возвращает (None, None, link, '', '')
    """
    try:
        art_resp = requests.get(link, timeout=10)
        art_resp.raise_for_status()
    except Exception:
        return None, None, link, '', ''

    art_soup = BeautifulSoup(art_resp.text, 'html.parser')

    # Заголовок
    title_tag = art_soup.find('h1')
    title = title_tag.get_text(strip=True) if title_tag else ''

    # Дата
    time_tag = art_soup.find('time')
    date = time_tag.get('datetime', '').split('T')[0] if time_tag else ''

    # Текст статьи
    content_div = art_soup.find('div', id='post-content-body')
    if not content_div:
        content_div = art_soup.find('div', class_='tm-article-body')
    text = content_div.get_text(strip=True) if content_div else ''

    # Хабы (теги)
    hubs = []
    hub_links = art_soup.find_all('a', class_='tm-publication-hub__link')
    for hub in hub_links:
        hubs.append(hub.get_text(strip=True))
    hubs_text = ' '.join(hubs)

    return date, title, link, text, hubs_text


# === ОСНОВНАЯ ЛОГИКА ===
def main():
    KEYWORDS = ['дизайн', 'фото', 'web', 'python']
    URL = 'https://habr.com/ru/articles/'

    response = requests.get(URL)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    articles = soup.find_all('article', class_='tm-articles-list__item')
    print(f'Всего статей: {len(articles)}\n')

    matching_articles = []

    for article in articles:
        link_tag = article.find('a', class_='tm-title__link')
        if not link_tag:
            continue
        link = 'https://habr.com' + link_tag['href']

        # Вызываем декорированную функцию
        date, title, _, text, hubs_text = parse_article(link)

        if date is None:  # ошибка при парсинге
            continue

        # Поиск ключевых слов
        search_text = f"{title} {text} {hubs_text}".lower()
        found = any(word.lower() in search_text for word in KEYWORDS)

        if found:
            result = f"Дата: {date}\nЗаголовок: {title}\nСсылка: {link}\n"
            matching_articles.append(result)

    # Вывод результата
    print(f'Подходящих статей: {len(matching_articles)}\n')

    with open('result.txt', 'w', encoding='utf-8') as f:
        for article in matching_articles:
            print(article)
            f.write(article + '\n')

    print("Результат сохранён в файл result.txt")
    print("Логи записаны в main.log")


# === ЗАПУСК ===
if __name__ == '__main__':
    # Удаляем старый лог, если есть
    if os.path.exists('main.log'):
        os.remove('main.log')
    main()