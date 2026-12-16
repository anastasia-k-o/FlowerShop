# SonnetFlora · защита Docker за 5–7 минут

Открой два окна PowerShell в корне FlowerShop. В первом выполняй команды, во втором смотри логи. Рядом открой Dockerfile, .dockerignore, compose.yaml, .env.example и README.md. Используй учебные данные.

## До занятия

Сейчас Docker Desktop установлен в профиле пользователя. Если терминал не находит docker, выполни в каждом окне:

~~~powershell
Set-Location "$HOME/PycharmProjects/FlowerShop"
$env:Path="$HOME/AppData/Local/Programs/DockerDesktop/resources/bin;$env:Path"
docker version
docker compose version
docker compose config --services
~~~

Если Docker Desktop выключен, запусти его. Вывод последней команды должен содержать db и web. В проекте нет Redis. До занятия собери образ, чтобы зависимости уже были в кэше.

**Проверь сдаваемую версию.** git clone копирует историю коммитов. Незакоммиченные изменения в клон не попадут. Проверь адрес origin, он записан как FlowerShop.git, а ссылка задания ведёт на SonnetFloraWeb. После сохранения изменений в Git и публикации проверь нужную ветку:

~~~powershell
git status --short
git remote -v
git rev-parse HEAD
git ls-remote https://github.com/anastasia-k-o/SonnetFloraWeb.git refs/heads/master
~~~

Если сдаёшь master, сравни хеши. Для чистой проверки освободи порт 8000, клонируй опубликованную ветку в новый каталог. Имя проекта должно быть новым, иначе можно подключить старый том.

~~~powershell
docker compose down
$demo = 'sonnet' + (Get-Date -Format yyyyMMddHHmmss)
git clone -b master https://github.com/anastasia-k-o/SonnetFloraWeb.git "../$demo"
Push-Location "../$demo"
docker compose -p $demo up -d --build --wait
docker compose -p $demo ps
~~~

Повтори POST и GET из шага 2. Затем вернись в основной проект:

~~~powershell
docker compose -p $demo down
Pop-Location
~~~

## 1. Запуск · 45 секунд

«У меня интернет-магазин на Django и Django REST Framework. Compose запускает два сервиса. Образ web собирается из Dockerfile. Для db используется готовый образ PostgreSQL 14. При старте Django сам применяет миграции».

~~~powershell
docker compose up -d --build --wait
docker compose ps
docker ps
~~~

-d запускает в фоне, --build собирает образ перед запуском, --wait ждёт готовности. compose ps показывает проект, docker ps показывает работающие контейнеры всего движка. Для остановленных добавь -a. У web и db должно быть healthy. У db запись 5432/tcp без привязки к порту компьютера. Магазин доступен на http://127.0.0.1:8000/.

## 2. Создание, чтение и логи · 1 минута

Во втором окне запусти просмотр логов. Ctrl+C завершит просмотр, сервис продолжит работу.

~~~powershell
docker compose logs --tail 10 -f web
~~~

В первом окне создай уникальную запись. Сохрани окно открытым, переменные понадобятся дальше.

~~~powershell
$u = 'http://127.0.0.1:8000/api/flower/'
$name = 'Rose' + (Get-Date -Format HHmmss)
curl.exe -i -d "type=Rose&name=$name&colour=White" $u
curl.exe -i "${u}?demo=defense"
~~~

Покажи имя и id из POST, затем то же имя в flowerdata и на http://127.0.0.1:8000/flower. Параметр demo помечает ручной запрос в логе. В этом приложении POST возвращает 200. Реально проверенная строка до добавления записи:

~~~text
web-1  | [16/Dec/2026 16:42:35] "GET /api/flower/?demo=defense HTTP/1.1" 200 18
~~~

200 — HTTP-статус, 18 — размер тела ответа в байтах. Django пишет метод, путь и статус в поток логов контейнера. Обычные GET /api/flower/ каждые 5 секунд делает healthcheck. Тело POST в этой строке не выводится.

## 3. Пересоздание и сохранность · 1 минута

~~~powershell
docker compose ps -q db
docker volume ls --filter label=com.docker.compose.volume=postgres_data
docker compose down
docker compose up -d --wait
docker compose ps -q db
curl.exe -s $u | Select-String -SimpleMatch $name
~~~

«ID контейнера изменился. Запись осталась, потому что данные PostgreSQL лежат в именованном томе flowershop_postgres_data. Compose подключил его обратно в /var/lib/postgresql/data. Имя тома зависит от имени проекта».

Если просят **удалить и создать только db**, вместо полного down покажи:

~~~powershell
docker compose stop db
docker compose rm -f db
docker compose up -d --no-deps --wait db
curl.exe -s $u
~~~

После rm команда start не поможет, контейнера уже нет. up создаст новый. Чтобы пересоздать только web одной командой, используй docker compose up -d --force-recreate --no-deps --wait web.

**Не запускай down -v на основной базе.** Он удаляет и объявленный здесь том. На пустом томе миграции снова создадут восемь учебных букетов, поэтому проверяй именно своё уникальное имя. Файлы, вручную загруженные в /app/media, находятся в слое web и при пересоздании web пропадут. Исходные фото возвращаются из образа.

## 4. Остановка одного сервиса · 1 минута

~~~powershell
docker compose stop db
docker compose ps -a
curl.exe -s -o NUL -w "%{http_code}" $u
docker compose logs --tail 200 web | Select-String 'OperationalError' | Select-Object -Last 2
docker compose start db
docker compose up -d --wait db
curl.exe -i $u
~~~

«Я остановила только PostgreSQL. Процесс Django продолжает работать, но запрос к данным вернул 500. В логах web видна ошибка подключения. После запуска db запрос снова возвращает 200. Перезапуск web не потребовался».

start запускает существующий контейнер, следующая команда дожидается готовности. Во время сбоя web может стать unhealthy после нескольких неудачных проверок. depends_on управляет порядком запуска. Автоматического восстановления зависимостей при последующем сбое он не обеспечивает. Фактический вывод эксперимента смотри в README. После пересоздания для наблюдения за новым контейнером снова запусти logs -f.

## 5. exec и run · 40 секунд

~~~powershell
docker compose exec web python manage.py check
docker exec $(docker compose ps -q web) python --version
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT id, name FROM main_flower;"'
~~~

compose exec принимает имя сервиса web. docker exec принимает имя или ID работающего контейнера. Здесь PowerShell подставляет ID. Проверено на проекте — Django сообщил System check identified no issues, версия Python 3.11.18. SQL показывает те же записи напрямую в PostgreSQL.

Для интерактивной оболочки подойдут docker compose exec web sh и docker exec -it flowershop-web-1 sh. Для выхода набери exit. docker run создаёт новый контейнер из образа. docker compose run --rm web python --version создаёт разовый контейнер по описанию сервиса и удаляет его после завершения. RUN в Dockerfile выполняется во время сборки.

## 6. Что объяснить по файлам · 1–2 минуты

### Dockerfile

- Образ — шаблон с файлами и настройками. Контейнер — экземпляр образа со своим записываемым слоем.
- FROM python:3.11-slim AS build начинает первую стадию. WORKDIR задаёт текущий каталог /app. Сначала COPY переносит только requirements.txt.
- RUN pip install устанавливает пакеты в /install. --no-cache-dir отключает собственный кэш pip. Кэш слоёв Docker продолжает работать.
- Второй FROM начинает стадию запуска. COPY --from=build /install/ /usr/local/ переносит установленные пакеты и команды. COPY flowershop/ . отдельно добавляет код, миграции, шаблоны и фото. В обеих стадиях один базовый образ. Выигрыш в размере здесь не измерялся.
- EXPOSE 8000 документирует порт. Для работы с ports он необязателен. Порт публикует Compose. Django слушает 0.0.0.0 внутри контейнера, на компьютере доступ ограничен 127.0.0.1.
- CMD задаёт команду запуска. Команда записана в оболочке. && запускает вторую команду после успешной первой. Если migrate завершится с ошибкой, сервер не запустится. exec заменяет оболочку процессом Python. --noreload выключает автоперезапуск сервера разработки.
- Для демонстрации кэша в чистой копии собери образ, добавь комментарий только в front/views.py и повтори сборку. В README сохранён фактический вывод CACHED для pip и DONE для COPY исходников.

~~~powershell
docker compose --progress=plain build web
Add-Content flowershop/front/views.py '# cache demo'
docker compose --progress=plain build web
~~~

### .dockerignore и .gitignore

.dockerignore определяет, что попадёт в контекст сборки. ** исключает всё, строки с ! возвращают каталог flowershop и его содержимое. Затем исключаются .env, кэши, локальные настройки и служебные каталоги. .gitignore управляет добавлением неотслеживаемых файлов в Git.

### compose.yaml и .env.example

- build: . задаёт контекст сборки в корне. Сервисы подключены к общей сети Compose. Django подключается по адресу db:5432. localhost внутри web указывал бы на сам web.
- Верхний volumes внутри db подключает хранилище. Нижний volumes объявляет именованный том. База сохраняется между запусками с одним именем проекта.
- environment передаёт значения процессам контейнера. Оба сервиса получают одинаковые имя базы, логин и пароль. DB_HOST и DJANGO_SECRET_KEY нужны приложению.
- .env.example — шаблон с учебными значениями. Локальный .env исключён из Git. В чистом клоне достаточно значений по умолчанию. В ${POSTGRES_DB:-flora} значение flora используется при отсутствующей или пустой переменной. Файл .env рядом с compose.yaml служит источником подстановок. При необходимости до первого запуска скопируй шаблон командой Copy-Item .env.example .env, если файла ещё нет. Не публикуй личные секреты. Изменение пароля в .env не меняет пароль уже созданной роли PostgreSQL.
- pg_isready проверяет готовность PostgreSQL принимать подключения. Compose подставляет имя пользователя и базы из переменных или использует значения по умолчанию. depends_on с service_healthy задерживает запуск web до готовности db. Проверка web обращается к HTTP и читает таблицу.
- Для безопасного показа структуры используй docker compose config --services и docker compose config --volumes. Полный config может показать пароли.
