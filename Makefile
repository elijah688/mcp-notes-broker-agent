
.PHONY: client server db_up db_down db_init

server:
	uv run python server.py


client:
	uv run python client.py

# Start Postgres container
db_up:
	docker-compose up -d
	@echo "Waiting for Postgres to be ready..."
	@until docker exec pg pg_isready -U postgres -d postgres > /dev/null 2>&1; do \
		echo -n "."; \
		sleep 1; \
	done
	@echo "\nPostgres is ready. Applying schema..."
	@docker exec -i pg psql -U postgres -d postgres < sql/schema.sql
	@echo "Database initialized."

# Stop Postgres container
db_down:
	docker-compose down

