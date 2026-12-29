from random import choice
from shlex import quote

from flask import make_response, redirect, render_template, request, url_for

from routes.jokes import JOKES


PAGES = {"index": "Home", "projects": "Projects", "whoami": "Whoami", "contact": "Contact"}
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[36m"
GREEN = "\033[32m"
MAGENTA = "\033[35m"


def wants_html(req):
    ua = req.headers.get("User-Agent", "").lower()
    accept = req.headers.get("Accept", "")
    if "text/html" in accept and "curl" not in ua:
        return True
    return bool(ua) and "curl" not in ua and "wget" not in ua


def curl_command(profile, path):
    return f"curl {quote(profile['site_url'] + path)}"


def terminal_page(page, profile):
    title = profile["name"] if page == "index" else PAGES[page]
    lines = [f"{BOLD}{CYAN}{title}{RESET}", f"{DIM}{'─' * 64}{RESET}"]
    if page == "index":
        setup, punchline = choice(JOKES)
        lines += [
            "Welcome.",
            "",
            "This site adapts to how you arrive.",
            f"{GREEN}Browser{RESET} → HTML",
            f"{GREEN}curl{RESET}    → terminal-native output",
            "",
            f"{DIM}Try:{RESET}",
            *(f"  {curl_command(profile, url_for(other))}" for other in PAGES if other != page),
            "",
            f"{MAGENTA}{setup}{RESET}",
            punchline,
        ]
    elif page == "projects":
        for project in profile["projects"]:
            lines += [
                f"{GREEN}{project['name']}{RESET}",
                f"  {project['description']}",
                f"  {project['url']}",
                "",
            ]
    elif page == "whoami":
        bio = profile["bio"]
        lines += [profile["name"], "", bio["headline"], ""]
        for paragraph in bio["paragraphs"]:
            lines += [paragraph, ""]
        lines += [f"{GREEN}Interests{RESET}", *(f"  - {item}" for item in bio["interests"])]
    elif page == "contact":
        for contact in profile["contacts"]:
            lines += [f"{GREEN}{contact['label']}{RESET}", f"  {contact['url']}", ""]
    return make_response("\n".join(lines).rstrip() + "\n", {"Content-Type": "text/plain; charset=utf-8"})


def register_routes(app, profile):
    def view(page):
        if not wants_html(request):
            return terminal_page(page, profile)
        return render_template(
            "base.html",
            page=page,
            title=profile["name"] if page == "index" else PAGES[page],
            pages=PAGES,
            profile=profile,
            curl=curl_command(profile, url_for("index")),
            jokes=JOKES,
            joke=choice(JOKES),
        )

    for page in PAGES:
        path = "/" if page == "index" else f"/{page}"
        app.add_url_rule(path, page, view, defaults={"page": page})

    @app.route("/<path:name>")
    def fallback(name):
        return redirect(url_for("index")) if wants_html(request) else terminal_page("index", profile)

    @app.after_request
    def vary_by_client(response):
        if request.endpoint in PAGES or request.endpoint == "fallback":
            response.vary.update(("Accept", "User-Agent"))
        return response
