const links = [...document.querySelectorAll("#page-navigation a[data-page]")];
const routes = new Map(links.map((link) => [link.pathname, link]));
const home = document.getElementById("page-index");
const setup = document.getElementById("joke-setup");
const punchline = document.getElementById("joke-punchline");
const jokes = JSON.parse(document.getElementById("jokes").textContent);
let jokeTimer;

function stopJokes() {
  clearInterval(jokeTimer);
  jokeTimer = undefined;
}

function syncJokes() {
  stopJokes();
  if (!home.hidden && !document.hidden && jokes.length > 1) {
    jokeTimer = setInterval(() => {
      const next = jokes.filter(([question]) => question !== setup.textContent);
      const [question, answer] = next[Math.floor(Math.random() * next.length)];
      setup.textContent = question;
      punchline.textContent = answer;
    }, 10_000);
  }
}

function showPage(active, focusHeading = false) {
  let heading;
  for (const link of links) {
    const section = document.getElementById(`page-${link.dataset.page}`);
    section.hidden = link !== active;
    if (link === active) {
      link.setAttribute("aria-current", "page");
      heading = section.querySelector("h1");
    } else {
      link.removeAttribute("aria-current");
    }
  }
  document.title = heading.textContent;
  if (focusHeading) {
    heading.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }
  syncJokes();
}

for (const link of links) {
  link.addEventListener("click", (event) => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey ||
        event.ctrlKey || event.shiftKey || event.altKey) {
      return;
    }
    event.preventDefault();
    if (link.href !== window.location.href) {
      history.pushState(null, "", link.href);
      showPage(link, true);
    }
  });
}
window.addEventListener("popstate", () => {
  const link = routes.get(window.location.pathname);
  if (link) showPage(link);
});
window.addEventListener("pagehide", stopJokes);
window.addEventListener("pageshow", syncJokes);
document.addEventListener("visibilitychange", syncJokes);

const copy = document.getElementById("copy-command");
const command = document.getElementById("curl-command");
const status = document.getElementById("copy-status");
copy.hidden = false;
copy.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(command.textContent);
    status.textContent = "Copied to clipboard.";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(command);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    status.textContent = "Copy unavailable. The command is selected for manual copying.";
  }
});
