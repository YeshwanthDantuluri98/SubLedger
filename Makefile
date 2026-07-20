install:
	pip install -r requirements.txt

migrate:
	python manage.py migrate

run:
	python manage.py runserver 0.0.0.0:8000

test:
	python manage.py test

docker-up:
	docker compose up --build

docker-down:
	docker compose down