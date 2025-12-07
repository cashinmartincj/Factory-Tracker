# Introduction 
## Status: Dev

This repo creates a SFS Live Tracker for the Factory focusing on: 

- **Tracker**: replicating the structure of spreadsheets
- **Monitoring**: evaluating the manufacturing output and efficiency of the Howick Machine and Assembly Jigs  
- **Planning**: forecast machine and assembly times given design specs of frames
- **Scheduling**: automate scheduling of Howick run list 


# Project structure 

- live_tracker/
     - backend/
          - __init__.py
          - admin.py
          - apps.py
          - requirements.txt
          - Dockerfile
          - models.py
          - tests.py
          - db_connection/
               - jigs.db_connection.py
          - preprocessing/
               - jigs_area/
                    - manufacturing_stats.py
                    - head_count_stats.py
          - views/
               - views_jigs.py
     - live_tracker/
          - __init__.py
          - agi.py
          - settings.py
          - urls.py
          - wsgi.py
     - manage.py
     - docker-compose.yaml






## Backend logic

- **db_connection**: Handles only database connections and raw SQL — keeps DB code clean and centralized.
- **pre_processing**: data trasformations.
- **views**: Exposes pre_processed data to API endpoints using JSON.



# Tech Stack

- **Framework**: Djang
     - Front-end: React Vite
     - Back-end: Python





