#!/usr/bin/env -S uv run --script
# encoding: utf-8

from contextlib import contextmanager
from os.path import dirname, join, realpath
from os import system
from shlex import join as shjoin
from sys import argv, exit


CURR_DIR = dirname(realpath(__file__))
APP_DIR = join(CURR_DIR, 'app')
PYTHONPATH_PREFIX = 'PYTHONPATH="${PYTHONPATH}:$(pwd)" '

TASKS = {}


def task(func):
    TASKS[func.__name__] = func
    return func


@contextmanager
def lcd(path):
    def local(cmd):
        return system(f'cd "{path}" && {cmd}')

    yield local


@task
def build_static():
    'build js and css'

    with lcd(APP_DIR) as local:
        # js
        local('cp -r vendor static')
        local('coffee --print static-src/app.coffee | uglifyjs > static/app.js')

        # css
        local('sass static-src/style.sass > static/style.css')


@task
def deploy():
    'update production with latest changes'

    validate_blueprint()
    system('git push --force origin HEAD:master')
    visit()
    system('open https://dashboard.render.com')


@task
def runserver():
    'run locally'

    with lcd(CURR_DIR) as local:
        local(PYTHONPATH_PREFIX + 'uv run app/generator.py &')
        local('./manage.py watch &')
        local('f() { sleep 1.2; open http://localhost:8000; }; f &')
        local(PYTHONPATH_PREFIX + 'uv run app/server.py')


@task
def publish():
    'publish to GitHub and deploy to production'

    deploy()
    system('git push')


@task
def validate_blueprint():
    'check render.yaml, exit on failure'

    with lcd(CURR_DIR) as local:
        if local('render blueprints validate render.yaml -o text') != 0:
            exit('render.yaml validation failed')


@task
def visit():
    'visit links.narf.pl'
    system('open https://links.narf.pl/')


@task
def watch():
    'on source changes, rebuild HTML and reload Safari'

    reload_safari = shjoin([
        'osascript', '-e',
        'tell application "Safari" to do JavaScript '
        '"window.location.reload()" in front document',
    ])
    # `wait` keeps the command alive until the build finishes
    on_change = f'{PYTHONPATH_PREFIX}uv run app/generator.py & sleep 1; {reload_safari}; wait'

    watchexec = shjoin([
        'watchexec',
        '--postpone',  # runserver does the initial build
        '--on-busy-update=queue',
        '--watch=app',
        '--watch=posts',
        '--ignore=app/build/**',
        '--ignore=app/static/**',
        '--',
        on_change,
    ])

    with lcd(CURR_DIR) as local:
        local(watchexec)


if __name__ == '__main__':
    TASKS[argv[1]]()
