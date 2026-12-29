# Browser and terminal portfolio

A small Flask portfolio with two views of the same profile: a website for
browsers and terminal-friendly text for `curl`. Both include projects, a bio,
and contact links.

## Run locally

Use Python 3.14 or 3.15. For example:

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open <http://localhost:8080> in a browser, or try the terminal view:

```sh
curl http://localhost:8080/projects
```

## Customize the profile

```sh
mkdir -p instance
cp profile.example.json instance/profile.json
```

Edit `instance/profile.json` and restart the app to see your changes in both
views. Set `site_url` to the site's origin, without a path. Keep it at
`http://localhost:8080` for local use.

Git ignores `instance/profile.json`. With no custom profile, the app uses
`profile.example.json`. Only add information you intend to publish.

## Run the tests

```sh
python -m unittest discover -s tests
```
