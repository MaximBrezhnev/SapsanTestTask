start_localdb:
	touch .env  # Создание пустого .env для обхода стандартной механики docker-compose*
	docker compose -f docker-compose.localdb.yml --env-file ./src/.env up -d --build
dev:
	touch .env  # Создание пустого .env для обхода стандартной механики docker-compose*
	docker compose --env-file ./src/.env up -d --build
ruff_fix:
	run ruff format . && run ruff check --fix . && run ruff check --fix --select I .


# *Без данной команды docker compose не даст использовать .env-файлы в директориях, отличных от места
# расположения docker-compose файла.