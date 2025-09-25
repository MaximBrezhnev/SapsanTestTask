FROM python:3.12-slim

RUN mkdir app
WORKDIR /app

# Обновляем pip и ставим Poetry
RUN pip install --upgrade pip setuptools wheel
RUN pip install poetry
RUN poetry config virtualenvs.create false

# Копируем pyproject.toml и poetry.lock
COPY ./pyproject.toml ./poetry.lock /app/

# Аргумент сборки ENV (api, worker)
ARG ENV

# Устанавливаем зависимости
RUN if [ "$ENV" = "api" ]; then \
        poetry install; \
  	elif [ "$ENV" = "worker" ]; then \
    	poetry install --with worker; \
    fi

# Копируем весь код
COPY . /app
