# Регистрация, авторизация и PostgreSQL

Нужны Python 3.10+, PostgreSQL и интерфейс в `poc/web/`.

## Запуск (Windows, PowerShell, из папки PA2)

1. Установить PostgreSQL (postgresql.org/download), запомнить пароль пользователя `postgres`.
2. Выполнить:

```powershell
py -m pip install -r requirements-db.txt
& "C:\Program Files\PostgreSQL\<версия>\bin\createdb.exe" -U postgres campusvoice
$env:DATABASE_URL = "postgresql://postgres:ПАРОЛЬ@localhost:5432/campusvoice"
py run_db.py
```

Открыть http://127.0.0.1:8000. Таблицы создаются при первом запуске.

На macOS/Linux: `createdb campusvoice`, затем `python3 run_db.py`.

## Роли

Новый аккаунт получает роль student. Роль меняется только из терминала
(в нём тоже должна быть задана `DATABASE_URL`):

```
py run_db.py role <username> moderator
py run_db.py role <username> administrator
```

## Тесты

Отдельная пустая база: тесты **удаляют в ней таблицы**.

```powershell
& "C:\Program Files\PostgreSQL\<версия>\bin\createdb.exe" -U postgres campusvoice_test
$env:TEST_DATABASE_URL = "postgresql://postgres:ПАРОЛЬ@localhost:5432/campusvoice_test"
py -m unittest test_auth_db -v
```

## Ограничения прототипа

Только локальный HTTP (127.0.0.1), нет лимита попыток входа и восстановления пароля,
смена ролей не пишется в журнал. Сервер на стандартной библиотеке, а не на Django из ADR.
`run.py` (демо без базы) работает по-прежнему.
