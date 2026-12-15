# DevOps Lab · счётчик посещений

Учебный проект для домашнего сервера. Каждый запрос к / увеличивает счётчик. Можно перезапустить сервисы и проверить, какие данные переживут сбой.

```text
Браузер → Nginx :8080 → Python :8000 → PostgreSQL (все посещения)
                              │      ↘ Redis (после запуска Redis)
Grafana :3000 → Prometheus ───┘ /metrics
```

## 1. Первый эксперимент на Windows

Открой PowerShell в папке с app.py.

```powershell
python -m unittest -v
python app.py
```

1. Открой http://127.0.0.1:8000/ два раза. Число visits вырастет.
2. Открой http://127.0.0.1:8000/health и обнови несколько раз. Это проверка готовности сервиса.
3. Открой http://127.0.0.1:8000/metrics. Проверки здоровья не увеличили число посещений. Иначе мониторинг сам создавал бы трафик в статистике.
4. Нажми Ctrl+C, запусти приложение повторно. Счётчик хранится в visits.db (SQLite). Тесты используют отдельную временную папку.

Найди в app.py строку UPDATE visits. Почему после перезапуска число сохранилось? Процесс завершился, но файл остался на диске. В Docker эту задачу решает том pg.

## 2. Домашний Linux-сервер

Для Alpine Linux сначала смотри [подготовку сервера](ALPINE.md). Плейбук Ubuntu там не подходит.

Нужны Git, Docker Engine с Compose v2, openssl и доступ к Docker. Для закрытого репозитория понадобится авторизованный Git. Команды для Bash после публикации проекта:

```bash
git clone https://github.com/cartyqq/devops-project.git devops-lab
cd devops-lab
docker compose version
umask 077
if [ ! -e .env ]; then
  printf 'POSTGRES_PASSWORD=%s\nGRAFANA_PASSWORD=%s\n' "$(openssl rand -hex 24)" "$(openssl rand -hex 24)" > .env
fi
docker compose config --quiet
docker compose up -d --build
docker compose ps
curl -fsS http://127.0.0.1:8080/health
```

Если сервис ещё запускается, повтори curl через несколько секунд. При ошибке смотри `docker compose logs --tail 50 app web db`. Сохрани .env отдельно. Смена пароля в файле не меняет пароль в уже созданной базе.

В PowerShell на компьютере подставь свой SSH-адрес. Оставь окно открытым.

```powershell
ssh -N -L 8080:127.0.0.1:8080 -L 3000:127.0.0.1:3000 user@SERVER
```

Открой http://127.0.0.1:8080/ и http://127.0.0.1:3000/. В Grafana логин admin, пароль из GRAFANA_PASSWORD. Туннель шифрует соединение до сервера. Домена не требуется.

## 3. Проверка сбоя

В Grafana → Explore выбери Lab. Выполни по очереди `lab_visits_total`, `lab_redis_visits` и `up{job="counter"}`. Подожди два интервала сбора (20 секунд).

```bash
docker compose restart redis
docker compose stop app
docker compose logs --tail 20 web
docker compose start app
```

После первой команды проверь, что Redis обнулился, а PostgreSQL сохранил результат. После второй открой сайт, дождись 502 и значения up = 0. Через минуту сработает правило CounterDown. После старта дождись up = 1. Запиши время восстановления и добавь скриншот графика без секретов.

## 4. Резервная копия

```bash
file=$(bash scripts/backup.sh)
bash scripts/restore-test.sh "$file"
```

Скрипт загружает архив в отдельную базу, показывает счётчик и удаляет тестовую базу. Архив остаётся на сервере. Для защиты от поломки диска нужна отдельная копия на другом носителе. Для остановки используй `docker compose down`. Флаг -v удаляет тома с данными.

## 5. От коммита до релиза

[Workflow](.github/workflows/lab.yml) проверяет Python, собирает контейнеры, делает HTTP-запрос и проверяет восстановление. Push в main запускает публикацию протестированного образа в GHCR с тегом SHA коммита. Проверь вкладку Actions. Для публикации нужны права packages: write.

Для домашней сети удобнее обновлять приложение с самого сервера. Подставь SHA успешной сборки. Для приватного образа сначала авторизуй Docker в ghcr.io с правом чтения пакета.

```bash
bash scripts/deploy.sh ghcr.io/cartyqq/devops-project:SHA
```

Скрипт меняет только образ app и при ошибке проверки здоровья пытается вернуть предыдущий. Для ручного отката укажи предыдущий SHA. Изменения Compose и схемы базы требуют отдельного обновления. Автодеплой отключён. Обычный GitHub runner не видит частный адрес домашней сети.

[Расширения для Linux](OPERATIONS.md) · [Приложение](app.py) · [Сервисы](compose.yaml) · [Тест](test_app.py)

Учебные ограничения: встроенный HTTP-сервер Python, пользователь postgres с полными правами, один экземпляр каждого сервиса. Используй в изолированной лаборатории.

