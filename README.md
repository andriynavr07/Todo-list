# Todo list

A simple todo list site built with Django.

## Features

- Create, update and delete tasks with an optional deadline and tags
- Mark tasks as done and undo it
- Tasks are sorted from not done to done and from newest to oldest
- Create, update and delete tags

## Installation

```bash
git clone https://github.com/andriynavr07/Todo-list.git
cd Todo-list
python -m venv venv
source venv/bin/activate  # Windows (Git Bash): source venv/Scripts/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The site is available at http://127.0.0.1:8000/

## Tests

```bash
python manage.py test
flake8
```
