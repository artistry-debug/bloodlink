# BloodLink

## Run in Visual Studio
1. Install the "Python development" workload.
2. File > New > Project from Existing Code > Python, and choose this folder.
3. Open View > Terminal in this folder and run:

    python -m venv env
    env\Scripts\activate
    pip install -r requirements.txt
    python manage.py makemigrations core
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

4. Open http://127.0.0.1:8000

## Try it
Register a donor (O-, city Faisalabad). In a private window register a second user
in the same city and create a request. The donor then sees it and can accept.
Admins deactivate accounts and remove false requests at /admin.
