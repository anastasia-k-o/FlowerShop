# SonnetFlora · учебный цветочный магазин

Основа — [SonnetFloraWeb](https://github.com/anastasia-k-o/SonnetFloraWeb/tree/0fa4b79d6a81405090f372f225894252130f898d). Приложение использует Python 3.11, Django 5.0.6, Django REST Framework и PostgreSQL 14.

## Запуск из корня

Понадобятся Git, запущенный Docker с Linux-контейнерами и Compose v2 с поддержкой --wait. Освободите порт 8000. База flora создаётся в сервисе db на пустом томе. Устанавливать PostgreSQL на компьютер не требуется.

```powershell
docker compose up -d --build --wait
```

Откройте [каталог](http://127.0.0.1:8000/), зарегистрируйтесь и выберите букет. Повторное добавление увеличивает количество. В корзине укажите адрес. Оплата при получении, по одной записи заказа на каждый вид букета. В личном кабинете видна история. Вкладка «Цветы» показывает отдельные цветы из API.

Для локального запуска достаточно учебных значений из compose.yaml. Чтобы изменить их, до первого старта выполните `Copy-Item .env.example .env` и отредактируйте .env. PostgreSQL создаёт роль и базу только на пустом томе. Используйте вымышленные данные. Здесь включены DEBUG и сервер разработки, для части API изменения каталога доступны без авторизации.

```powershell
docker compose exec web python manage.py test front
docker compose exec web python manage.py createsuperuser
```

Вторая команда нужна только для [админки](http://127.0.0.1:8000/admin/). [Swagger](http://127.0.0.1:8000/swagger/). Загруженные вручную фото хранятся в контейнере и исчезают при пересоздании. Четыре учебных фото входят в образ.

## Как устроен запуск

Конфигурация перенесена в корень. На первой стадии pip устанавливает зависимости в /install. Во вторую через COPY --from попадают пакеты и исполняемые файлы из этого каталога. Исходники, шаблоны, миграции и фотографии копируются отдельно после установки. Локальная среда, настройки .env и кэши исключены. Сборка не требует локального Python.

Django получает настройки из переменных среды. Внутри сети Compose имя db разрешается в адрес PostgreSQL. Порт 5432 не опубликован. После проверки pg_isready по TCP приложение выполняет migrate, затем запускает HTTP-сервер. Миграция 0003 наполняет пустой каталог учебными букетами. Миграция 0004 добавляет пять цветов и четыре дополнения, а 0005 создаёт ещё четыре варианта букетов. Варианты используют фотографии исходных композиций. Проверка web читает таблицу цветов по HTTP. Пароли покупателей хешируются, оформление заказа и списание остатков выполняются в одной транзакции.

## Практика · PowerShell

Вывод ниже сохранён при первой проверке до расширения каталога. Сейчас в пустой базе после миграций уже есть пять цветов. У новой записи будет другой id, в ответе GET ищите Avalanche.

### 1. Чистая копия

Проверка проведена на локальном клоне снимка с изменениями. Для повторения из корня репозитория с сохранёнными в Git изменениями остановите текущий экземпляр и используйте свободное имя проекта с новым томом.

```powershell
docker compose down
git clone . ../flora-clean
Set-Location ../flora-clean
$env:COMPOSE_PROJECT_NAME = 'floraexam'
docker compose up -d --build --wait
$u = 'http://127.0.0.1:8000/api/flower/'
curl.exe -s -d "type=Rose&name=Avalanche&colour=White" $u
curl.exe -s $u
```

```text
Container floraexam-db-1 Healthy
Container floraexam-web-1 Healthy
{"id":1,"type":"Rose","name":"Avalanche","colour":"White"}
{"flowerdata": [{"type": "Rose", "name": "Avalanche", "colour": "White"}]}
```

POST создал запись, GET прочитал её из новой базы.

### 2. Кэш

После первой сборки изменяем только комментарий в исходнике тестовой копии.

```powershell
Add-Content flowershop/front/views.py '# cache check'
docker compose --progress=plain build
```

Фрагмент повторной проверки с ещё одним комментарием:

```text
#9 [build 4/4] RUN pip install --no-cache-dir --prefix=/install -r requirements.txt
#9 CACHED
#12 [stage-1 4/4] COPY flowershop/ .
#12 DONE 0.2s
```

До pip копируется только requirements.txt. Он остался прежним, поэтому сборщик повторно использовал слой зависимостей. Изменение views.py потребовало повторного копирования кода.

### 3. Пересоздание

Используем запись Avalanche из первого опыта.

```powershell
docker compose down
docker compose up -d --wait
docker volume ls --filter label=com.docker.compose.project=floraexam
curl.exe -s $u
```

```text
local     floraexam_postgres_data
{"flowerdata": [{"type": "Rose", "name": "Avalanche", "colour": "White"}]}
```

Команда down без флага -v оставляет именованный том. При том же имени проекта PostgreSQL подключает его снова.

### 4. Недоступность базы

```powershell
docker compose stop db
curl.exe -s -o NUL -w "%{http_code}" $u
docker compose logs web | Select-String 'django.db.utils.OperationalError'
docker compose up -d --wait db
curl.exe -s -w "%{http_code}" $u
```

```text
500
web-1  | django.db.utils.OperationalError: could not translate host name "db" to address: No address associated with hostname
Container floraexam-db-1 Healthy
{"flowerdata": [{"type": "Rose", "name": "Avalanche", "colour": "White"}]}200
```

После остановки контейнера имя db перестало разрешаться в сети Compose. После возврата базы следующий запрос выполнился без перезапуска web.

Завершение проверки в тестовой копии:

```powershell
docker compose down
Remove-Item Env:COMPOSE_PROJECT_NAME
```

## Защита за 5–7 минут

1. Запустите проект и покажите состояние сервисов командой `docker compose ps`.
2. Выполните POST и GET из первого опыта. Покажите запись также на странице /flower.
3. Повторите третий опыт и объясните назначение тома.
4. Откройте Dockerfile, покажите границу стадий и вывод повторной сборки. Объясните, почему миграции выполняются при запуске web после проверки db.

