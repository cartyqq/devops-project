# Alpine Linux · домашний стенд

В PowerShell из каталога проекта проверь подключение. Замени USER и SERVER. При первом входе сравни отпечаток ключа с отпечатком на консоли сервера.

    ssh USER@SERVER "whoami; cat /etc/alpine-release; docker compose version"

Если Docker отсутствует, на обычном Alpine с OpenRC от root проверь доступность пакетов:

    apk policy docker docker-cli-compose bash git openssl curl

Если пакеты доступны, установи недостающие и запусти Docker:

    apk add docker docker-cli-compose bash git openssl curl
    rc-update add docker default
    rc-service docker start
    docker compose version

Если сервер уже обслуживает другие проекты, проверь свободные порты 8080 и 3000 и место на диске. Не перезапускай работающий Docker.

Для переноса без GitHub в PowerShell из папки проекта:

    scp ..\devops-project.bundle USER@SERVER:devops-project.bundle

На сервере в домашней папке:

    git clone -b main devops-project.bundle devops-lab
    cd devops-lab
    git remote set-url origin https://github.com/cartyqq/devops-project.git

Продолжай с umask 077 в разделе 2 README. Начни с базового Compose. Скрипты запускай через bash, стандартная оболочка Alpine — ash. Планировщик из плейбука Ubuntu здесь не применяется. Для автоматической копии на Alpine с работающим crond можно добавить в crontab пользователя с доступом к Docker строку, заменив путь на вывод pwd:

    15 2 * * * cd /absolute/path/devops-lab && bash scripts/backup.sh

Сначала проверь ручное создание и восстановление архива. Не открывай доступ к Docker через TCP.
