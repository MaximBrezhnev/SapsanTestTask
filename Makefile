start_localdb:
	touch .env
	docker compose -f docker-compose.localdb.yml --env-file ./src/.env up
