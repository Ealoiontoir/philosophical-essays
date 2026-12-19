# Задача: выложить Axis Veritatis на virtuvian.eu

## Контекст

На домене virtuvian.eu поэтапно опубликована серия работ:

| Портал | Работа | Путь на домене |
|---|---|---|
| Portal 18 | Noosphere · Ноосфера | `/noosphere/` |
| Portal 19 | Architecture of Power · Архитектура власти | `/architecture-of-power/` |
| — | From Infocracy to the Architecture of Cognition | `/from-infocracy-to-cognition/` |

Axis Veritatis продолжает эту серию и должна встать в тот же ряд.

## Что уже готово

Файлы лежат в репозитории `Ealoiontoir/philosophical-essays`, папка `axis-veritatis/`:

| Файл | Размер | Назначение |
|---|---|---|
| `index.html` | ~392 КБ | сама страница, русский в разметке |
| `en.json` | ~171 КБ | английская версия, 1159 блоков текста + 308 строк интерфейса |
| `og-axis-veritatis.jpg` | 1200×630 | обложка для карточек в соцсетях |

Содержимое менять не нужно. Задача — доставка и подключение.

## Шаг 1. Найти, откуда обслуживается virtuvian.eu

Это главное неизвестное. Проверено и исключено:

- домен **не** обслуживается из `Ealoiontoir/philosophical-essays`: страница, запушенная туда, по адресу `virtuvian.eu/axis-veritatis/` не появляется;
- в репозиториях `philosophical-essays`, `FMC`, `Spirit-of-Time` нет файла `CNAME`;
- репозитории `Ealoiontoir/virtuvian` и `Ealoiontoir/Ealoiontoir.github.io` недоступны или не существуют;
- на несуществующий путь домен отдаёт собственную страницу «Page unavailable · Virtuvian», то есть 404 кастомный, а не дефолтный GitHub Pages.

Установить фактического хостера: посмотреть DNS-записи virtuvian.eu, заголовки HTTP-ответа (`Server`, `Via`, `X-Served-By`), или настройки домена у регистратора. От этого зависит способ загрузки.

## Шаг 2. Выложить три файла

Разместить по путям, сохранив имена:

```
/axis-veritatis/index.html
/axis-veritatis/en.json
/axis-veritatis/og-axis-veritatis.jpg
```

Критично:

- **`en.json` обязателен.** Страница запрашивает его по относительному пути `en.json` рядом с `index.html`. Если файл недоступен, переключатель RU/EN прячется сам и страница остаётся одноязычной. Это задумано как деградация, а не ошибка.
- Файл должен отдаваться с `Content-Type: application/json` и быть доступен по HTTP. Через `file://` fetch блокируется политикой CORS, это нормально.
- Имя обложки должно совпасть: в метатегах прописан абсолютный путь `https://virtuvian.eu/axis-veritatis/og-axis-veritatis.jpg`.

Страница подгружает KaTeX с `cdn.jsdelivr.net` для формул и оттуда же контуры суши для глобуса. Если CDN недоступен, формулы покажутся как текст, а глобус отрисует сетку координат и узлы без береговых линий. Проекция считается своими средствами, внешняя библиотека не обязательна.

## Шаг 3. Добавить Портал 20 на /beacons-of-thought

В список story portals, после Портала 19, в той же разметке, что у существующих порталов.

- **Номер:** Portal 20
- **Заголовок:** Axis Veritatis
- **URL:** `/axis-veritatis/`

**Описание, EN:**

> The human being, artificial intelligence and the ontology of a shared reality. A continuation of Noosphere and Infocracy: an interactive map from the planet to the primary document, a field of evidence computed from the effective sample size, the prism of informational composition, mathematical laboratories and an open ledger of claims applied to the work itself. English and Russian.

**Описание, RU:**

> Человек, искусственный интеллект и онтология общей действительности. Продолжение «Ноосферы» и «Инфократии»: интерактивная карта от планеты к первичному документу, поле свидетельств, призма информационной композиции, математические лаборатории и открытый реестр утверждений, применённый к самой работе. Английский и русский.

Готовая самодостаточная карточка, если проще вставить блоком Embed Code, лежит рядом в `virtuvian-section.html`.

## Шаг 4. Проверить

1. `virtuvian.eu/axis-veritatis/?lang=ru` открывается, заголовок «AXIS VERITATIS / Над картой мира».
2. `virtuvian.eu/axis-veritatis/?lang=en` открывается, заголовок «Above the map of the world».
3. Переключатель RU/EN виден в шапке рядом со ссылкой Home. Если скрыт — значит `en.json` не отдаётся, проверить путь и код ответа.
4. `virtuvian.eu/axis-veritatis/en.json` возвращает 200 и валидный JSON.
5. Глобус в разделе «От планеты к документу» вращается перетаскиванием, узел открывает документ.
6. Переключение языка перерисовывает холсты и панели, а не оставляет их на прежнем языке.
7. Карточка в Facebook показывает обложку: проверить через Sharing Debugger, при необходимости сбросить кэш.
8. Портал 20 на `/beacons-of-thought` ведёт на рабочую страницу.

## Чего делать не нужно

- Не менять текст, разметку и скрипты `index.html`.
- Не переименовывать `en.json` и не встраивать его внутрь страницы: движок ждёт отдельный файл и без него корректно уходит в одноязычный режим.
- Не трогать уже опубликованные порталы 18 и 19.
