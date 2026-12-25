links
=====

[links][] collected by [narf][]

  [links]:  https://links.narf.pl/
  [narf]:   https://narf.pl/


## Running locally

```
brew install pyenv-virtualenv render
pyenv virtualenv links
pyenv activate links
pip install -r requirements-local.txt

./manage.py runserver
```


## Running on [Render](https://render.com)

this is a static site, configured in [`render.yaml`](render.yaml)
