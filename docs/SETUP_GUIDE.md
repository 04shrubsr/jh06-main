database setup guide:

1. Clone the repo  
2. just added the `.env` file instead of `.env.example` to make it easier to setup even though should be in .ignore
3. Run `docker compose up --build` in terminal, may have to download docker locally
4. Visit http://localhost:8000 should show if backend works
5. Visit http://localhost:5173 should show if frontend works

useful commands that could help:
-to run docker in the background so you can type: `docker compose up --build -d`
-to create tables and to populate them with bulding/meter data:`docker compose exec backend python -m app.database.populate`
-to make sure the tables exist: `docker compose exec db psql -U postgres -d building_dashboard -c "\dt"`
-stops all containers:`docker compose down`
-stops containers and deletes volumes(old db): `docker compose down -v`

# setup.sh file
Run chmod +x setup.sh to make the file executable
Now every time you run ./setup.sh from root directory, docker-compose.yml will set up the database, frontend and email automation. The next lines in the setup script populate the database with data by running 
- docker compose exec backend python -m app.database.populate

Before starting data reading. Please go into backend/app/files and delete the temp.txt from each of the provider folders. I.e BMS, Invisible, Meterology, Total and Trend.
- docker compose exec backend python -m app.database.read
.read will also activate automating data insertion into the database, after it is retrieved
