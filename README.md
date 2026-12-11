# AI-Lead-Hunter

**Run Django server**
python manage.py runserver

**WSL - change dirrectory**
cd /mnt/c/AAA_OLEG_AAA/OLEG/GIT-REPOS/AI-Lead-Hunter

**Start in the separate thread**
docker compose up --build -d

**Start project**
docker compose build
docker compose run --rm web python manage.py makemigrations
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser
# admin a@i.ua 12345
docker compose up

**Rebuild**
docker compose build --no-cache
docker compose up -d

##AAA

docker compose up -d
docker compose ps

