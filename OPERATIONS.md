# Дополнительные упражнения

## Linux и уведомления

На Linux можно запустить дополнительный сбор метрик хоста и логов Nginx. Перед первым запуском создай .env по README. Используй одни и те же файлы Compose на протяжении упражнения.

```bash
export COMPOSE_FILE=compose.yaml:linux.yaml
docker compose up -d --build
docker compose restart prometheus grafana
```

В Grafana Explore выбери Lab. Загрузка CPU в процентах — `100 - avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100`. Занятая память — `100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)`. Доступное место в байтах — `node_filesystem_avail_bytes{mountpoint="/"}`. Для логов выбери Loki и запрос `{job="nginx"}`. Сделай запрос на /, чтобы появилась запись. Логи сохраняются в томе, для длительной работы нужна ротация.

Для Telegram создай в Grafana Alerting контакт Telegram с токеном бота и ID чата. Отправь тестовое сообщение в свой чат. Создай Grafana-managed rule с запросом up{job="counter"}, последним значением ниже 1 и ожиданием 1m. Выбери созданный контакт. Это отдельное правило Grafana. Само правило Prometheus из alerts.yml только фиксирует сбой. Не добавляй токен в Git.

## Подготовка отдельной Ubuntu 24.04

Не применяй плейбук к уже работающему Docker без проверки пакетов. На управляющей Linux-машине с Ansible создай inventory.ini с группой [lab] и строкой SERVER ansible_user=USER. Подставь свои значения. Проверь план командой `ansible-playbook -i inventory.ini ansible/setup.yml --check -K`. Для применения убери --check. Задание cron ожидает проект в /home/USER/devops-lab. Проверь права на каталог резервных копий и свободное место.

## Опциональные компоненты

- infra/main.tf описывает платную виртуальную машину Hetzner, для домашнего сервера пропусти этот шаг. В каталоге infra выполни terraform init и terraform validate. Для plan нужны HCLOUD_TOKEN, server_type и public_key. Создание ресурсов не входит в локальный запуск.
- Caddyfile предназначен для будущего домена. При запуске Caddy на хосте переменная DOMAIN задаёт имя сайта. Для домашнего запуска оставь SSH-туннель.
- Задание deploy рассчитано на доступный по SSH сервер с заранее запущенным стеком и доступом к GHCR. Только при наличии такого соединения задай в GitHub Environment lab секреты SSH_TARGET (user@host), SSH_KEY и KNOWN_HOSTS с проверенным ключом хоста, затем переменную репозитория DEPLOY_ENABLED=true. Для домашней сети оставь её выключенной.
