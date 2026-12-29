# Browser and terminal portfolio

A small Flask portfolio with home, projects, bio, and contact pages. Open any
page in a browser for HTML or use `curl` for ANSI-styled plain text. Both use the
same profile.

The browser keeps navigation on one page without losing direct links or
Back/Forward support. Home includes a copyable `curl` command and rotates
through local, two-part jokes without calling an external service.

## Run locally

With Python 3.14 or 3.15:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Visit <http://localhost:8080> or run `curl http://localhost:8080/projects`.
To run the tests: `python -m unittest discover -s tests`.

## Customize the profile

```sh
mkdir -p instance
cp profile.example.json instance/profile.json
```

Edit the name, bio, project links and descriptions, and contact links. Set
`site_url` to the public origin (for example, `https://portfolio.example.com`,
without a path). All profile data is public, even when loaded from Secret
Manager. Do not include passwords, tokens, or private URL parameters. The app
falls back to `profile.example.json` if you don't configure a profile locally.

The local profile is ignored by Git and excluded from the Docker build context.
Set `PROFILE_JSON` to the full JSON document to override the local file at
runtime. For example, run `export PROFILE_JSON="$(cat instance/profile.json)"`
before `python app.py`.

## Deploy to Cloud Run

Before merging the profile migration, store the production profile as a
version of `portfolio-profile` in Google Secret Manager. Grant the Cloud Run
runtime service account Secret Manager Secret Accessor on that secret, and
set the GitHub Actions repository variable `PROFILE_SECRET_VERSION` to its
numeric version. The deployment workflow injects that version as
`PROFILE_JSON`. Cloud Run does not fall back to the sample profile. If the
version is not configured, the workflow stops before deploying.

Dependabot tracks Python, Docker, and GitHub Actions dependencies. The Test
workflow runs the Flask tests on pull requests and pushes to `main`.
