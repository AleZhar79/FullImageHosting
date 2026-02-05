# ImageHosting Project
[Техническое задание](python-2.MD)

## Бэкап
Выполни локально команду:
```commandline
docker exec -t postgres_ih /backup.sh
```
# Проект «Сервер картинок 2.0» (ImageHosting)

Проект реализует сервер загрузки, хранения и просмотра изображений с сохранением метаданных в базе данных PostgreSQL, серверным рендерингом списка изображений, пагинацией, удалением файлов и резервным копированием данных.  
Приложение запускается и работает через Docker Compose.

---

## Стек технологий

- Python 3.12
- HTTPServer (стандартная библиотека Python)
- PostgreSQL
- Nginx
- Docker / Docker Compose
- HTML / CSS / JavaScript

---

## Запуск проекта

```bash
docker compose up --build
## Доступные страницы

- Загрузка изображений: http://localhost/
- Список изображений: http://localhost/images-list

## Восстановление базы данных

docker exec -i postgres_ih psql -U postgres images_db < backups/backup_YYYY-MM-DD_HHMMSS.sql
## Восстановление базы данных

docker exec -i postgres_ih psql -U postgres images_db < backups/backup_YYYY-MM-DD_HHMMSS.sql
Ограничение размера загружаемых файлов настраивается в nginx.conf (client_max_body_size).

