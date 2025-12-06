# Отчёт по практике: «RPC, gRPC, Protobuf»

Сделала: Багуманова Аида, Р4207

## Краткое описание проекта

Этот проект реализует словарь / глоссарий терминов с доступом через gRPC-сервис и HTTP‑шлюз, фронтенд (статические страницы) и контейнеризацию через Docker / docker-compose.

## 1. Цель работы

- Реализовать сервис словаря терминов (глоссарий) с использованием gRPC и Protocol Buffers.

- Организовать контейнеризированное развёртывание приложения через Docker.

## 2. Архитектура решения. Основные компоненты

### 2.1. gRPC-сервис (`glossary_grpc`)

- Реализует все операции с терминами: добавление, обновление, удаление, поиск, получение списка.
- Использует Protocol Buffers для сериализации данных.
- Слушает порт `50051`.

### 2.2. REST API-обёртка (`glossary_gateway`)

- Создана на Flask.
- Принимает HTTP-запросы от фронтенда и транслирует их в gRPC-вызовы.
- Слушает порт `5000`.
- Обеспечивает работу фронтенда в браузере.

### 2.3. Фронтенд (`/static`)

- Простейший интерфейс с поиском терминов и визуализацией графа (MindMap).
- Доступен по адресу `http://localhost:5000/` после запуска контейнеров.

### 2.4. Docker Compose

- Поднимает оба контейнера (`glossary_grpc` и `glossary_gateway`) с необходимыми сетевыми связями.

## 3. Процесс реализации

### 3.1. Протокол Buffers

- Создан `glossary.proto` с описанием сообщений и сервиса Glossary.
- Сгенерированы файлы Python с помощью grpc_tools.protoc:

```
python3 -m grpc_tools.protoc -I./protobufs --python_out=. --grpc_python_out=. ./protobufs/glossary.proto
```

### 3.2. gRPC-сервис

- Реализован в `grpc_server/server.py`.
- Загружает исходные данные из JSON (`glossary_data.json`) и предоставляет методы сервиса.

### 3.3. REST-обёртка

- Реализована в `gateway/gateway.py`.
- Транслирует HTTP-запросы в gRPC-вызовы к `GlossaryStub`.

### 3.4. Docker

- Созданы Dockerfile для каждого сервиса:
  - `docker/Dockerfile.grpc` — gRPC-сервис.
  - `docker/Dockerfile.gateway` — REST-обёртка и фронтенд.
- Использован docker-compose.yml для поднятия сервисов и связи между ними.

### 3.5. Фронтенд

- Простая HTML/JS страница для:
- Поиска терминов.
- Отображения семантического графа (MindMap).

## 4. Демонстрация работы

**Получение списка терминов**

```
curl http://localhost:5000/api/terms | jq
```

![getterms](/screenshoots/get.png)

**Добавление нового термина**

```
curl -X POST http://localhost:5000/api/term \
-H 'Content-Type: application/json' \
-d '{"term":"NewTerm","definition":"Описание","sources":["https://example.com"]}'
```

![postterm](/screenshoots/post.png)

**Получение конкретного термина**

```
curl http://localhost:5000/api/term/1 | jq
```

![getid](/screenshoots/getid.png)

**Обновление термина**

```
curl -X PUT http://localhost:5000/api/term/1 \
-H 'Content-Type: application/json' \
-d '{
  "term": "gRPC Updated",
  "definition": "Обновлённое описание",
  "sources": ["https://grpc.io/", "https://developers.google.com/protocol-buffers"]
}'
```

![put](/screenshoots/put.png)

**Удаление термина**

```
curl -X DELETE http://localhost:5000/api/term/1 | jq
```

![delete](/screenshoots/delete.png)

**Получение MindMap**

```
curl http://localhost:5000/api/graph | jq
```

![mindmap](/screenshoots/mindmap.png)

**MindMap**

Доступен по адресу:

`http://localhost:5000/graph`

Отображает термины как узлы и связи между ними как рёбра графа.

## 5. Инструкции по запуску

Клонирование репозитория:

```
git clone https://github.com/aidabag/grpc_practice
cd grpc_practice
```

Подготовка окружения:

```
python3 -m venv venv
source venv/bin/activate   # Linux / macOS
# .\venv\Scripts\activate  # Windows

pip install -r gateway/requirements.txt
pip install -r grpc_server/requirements.txt
```

Собрать и запустить контейнеры:

```
docker compose build --no-cache
docker compose up -d
```

Остановка контейнеров:

```
docker compose down
```

Проверить работу:

gRPC-сервис доступен на localhost:50051 (можно использовать grpcurl или Python-клиент).

REST API и фронтенд — на localhost:5000.

## 6. Результаты

- gRPC-сервис полностью функционирует: добавление, обновление, удаление, поиск терминов.
- REST API позволяет тестировать сервис через браузер или curl.
- Фронтенд отображает термины и MindMap (граф терминов и связей).
- Все компоненты контейнеризированы и запускаются через Docker Compose.

## 7. Исследовательская часть

**Статья 1** - Popular API Technologies REST, GraphQL and gRPC

**Ссылка**: https://www.theseus.fi/bitstream/handle/10024/864399/Ali_Omer.pdf?sequence=2&isAllowed=y

В данной статье автор сравнивает подходы REST, GraphQL и gRPC для организации API микросервисов. REST подходит для внешних клиентов благодаря простоте и читаемости JSON, GraphQL позволяет получать только необходимые данные, уменьшая избыточность, а gRPC обеспечивает высокую производительность и низкую задержку для внутреннего взаимодействия между сервисами. Автор делает вывод, что выбор технологии зависит от целей системы: комбинированный подход позволяет использовать преимущества каждой технологии, учитывая требования к производительности, масштабируемости и удобству использования.

**Статья 2** - ComparativeAnalysisofRESTful,GraphQL,and gRPC APIs: Perfomance Insight from Load and Stress Testing

**Ссылка**: https://jurnal.atmaluhur.ac.id/index.php/sisfokom/article/view/2315/1300

В данной статье авторы провели экспериментальное сравнение трёх популярных API‑архитектур — RESTful API, GraphQL и gRPC — с помощью нагрузочного (load) и стресс‑тестирования. В качестве нагрузки они использовали набор из 1000 записей, моделирующих реальные записи базы данных, и измеряли такие метрики, как время отклика (response time), время загрузки под нагрузкой, нагрузку на CPU и память, проценты успешных и неуспешных запросов.

На основании этого исследования можно сделать вывод, что нет «универсального» API‑подхода, подходящего для всех задач. REST может быть приемлем, если требуется просто обрабатывать большое число «простых» запросов, где не критична экономия ресурсов и стабильность под пиковыми нагрузками; GraphQL — если важна ресурсная эффективность и стабильность, особенно при сложных запросах и переменной нагрузке; а gRPC — когда необходим баланс между производительностью, стабильностью и эффективностью, особенно для межсервисного взаимодействия или систем с высоким уровнем нагрузки.
