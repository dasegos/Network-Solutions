``# Микросервис для CRUD-операция с заявки (ТЗ)

## Содержание

- Запуск на локальной машине
- Backend
    - Настройки
    - База данных
        - модели БД
        - CRUD-сервис
    - Аутентификация 
    - Эндпоинты (хэндлеры)
    - Схемы
    - Swagger UI
- Frontend


## Запуск на локальной машине


## Backend

### Настройки
Глобальные настройки приложения хранятся в файле `settings.py`.

### База данных

#### Модели БД
База данных хранит в себе только одну таблицу (сущность) - таблицу заявок. 

```
class Request(Base):
    __tablename__ = 'requests'
    
    id          : Mapped[intpk]
    title       : Mapped[str]      = mapped_column(String, nullable=False)
    description : Mapped[str]      = mapped_column(String(1000), nullable=True)
    status      : Mapped[Status]   = mapped_column(Integer, default=Status.new)
    priority    : Mapped[Priority] = mapped_column(Integer, default=Priority.normal)
    created_at  : Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at  : Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    @validates('title')
    def validate_titlw(self, key, value):
        if not(3 <= len(value) <= 120):
            raise ValueError('The string length must be between 3 and 120 characters.')
        return value
`````