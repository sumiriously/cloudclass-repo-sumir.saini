# Tiki Surf Shop — Project Documentation

This is the final documentation for the course e-commerce application. It covers the purpose of the shop, the features, the problems that came up, how the system is configured, and the last test pass.

Repository: https://github.com/sumiriously/cloudclass-repo-sumir.saini

The five-slide presentation is in `PRESENTATION.md`, `PRESENTATION.pptx`, and `PRESENTATION.pdf`.

## Project Overview

Tiki Surf Shop is a small storefront for boards, apparel, and accessories. A shopper can browse the catalog, keep a cart, and place an order without creating an account first. The order, its line items, and a text receipt remain after the cart is cleared. A customer who later registers with the same email can see those orders. One staff account can see every order, move it through fulfillment, manage an inventory list, and watch the running process.

The application is a Flask program in `ecommerce_app`. A second program in `load_balancing` is a local lesson in spreading traffic across four copies of a page. That demo is not the shop. The two programs both want port 5000, so only one of them should be running at a time.

Checkout does not charge a card. The confirmation page says that no payment was collected. The value of checkout is the saved order and the receipt, not a payment gateway.

The shop is meant for an independent surf shop: one owner, one employee, and customers who want a short catalog. It is not a marketplace and it does not keep a long history of server metrics after the process stops.

## Application Features

### Accounts

Visitors can register, log in, and log out in the browser. The same actions exist as JSON endpoints (`/register`, `/login`, `/logout`). A password must be at least 8 characters, and the email must look like an email address. Passwords are stored as hashes. A wrong password returns an error and does not reveal which field was wrong.

The staff account is the address in `ADMIN_EMAIL`. That flag is applied when the person registers or logs in. There is no separate admin password.

### Catalog, cart, and inventory

The public catalog lives in `ecommerce_app/app/catalog.py`. It does not depend on the database, so a fresh install still has products. `/ui/shop` shows the catalog as cards and can filter by category. Each product has a detail page. Out-of-stock items cannot be added.

The cart is stored in the Flask session. A shopper can add a quantity, change it, remove one item, or clear the cart. One product is limited to 20. The navigation bar shows the cart count.

Signed-in users can add products on the Inventory page. The product API supports list, create, update, and delete. Create, update, and delete require a login. Those inventory rows are separate from the public catalog.

### Orders and receipts

Checkout asks for a name and email, then saves an order with its line items, total, and a status of `placed`. The cart is cleared and the browser is redirected to the confirmation page, so a refresh does not place a second order. The confirmation page has an order number and a receipt download.

A customer who logs in with the same email sees only those orders. Another account cannot open them. Staff see every order and can set the status to placed, processing, shipped, delivered, or cancelled. Orders can be filtered by status.

Each order writes a text receipt. When DigitalOcean Spaces credentials are set, the file is uploaded as a private object. When those credentials are blank, or the upload fails, the same receipt is saved under `ecommerce_app/instance/receipts/`. The order page says which place holds the file. Only someone allowed to see the order can download it.

### Monitor and security

`/ui/monitor` is visible to the staff account while that shop process is running. It shows uptime, request count, client errors, server errors, failed sign-ins, and the latest 15 requests with method, path, status, and duration. Three or more failed sign-ins show a warning. The counter does not store the password or the attempted email. Static files are skipped so CSS requests do not fill the list. The same request line is written to the application log. Counts live in memory and reset when the process stops.

`/health` stays public. It reports that the process is up, plus uptime and the request total. It does not include paths or the failed-sign-in count.

Responses include `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and a content security policy of `default-src 'self'`. Session cookies are HTTP-only and use `SameSite=Lax`. `SESSION_COOKIE_SECURE` turns on the secure cookie flag when the site is served over HTTPS. Request bodies are limited to 16 MB.

### Load-balancer demonstration

`load_balancing/` runs four copies of a small page and one round-robin balancer on port 8000. A down target is skipped. `/pool` lists the targets and whether each health check passed. The extra processes are started by hand. A cloud platform would start them from a metric such as CPU or request rate.

## Cloud integration

The shop is written so a host can attach cloud services with environment variables. This submission runs locally. Spaces keys are not set, so receipts stay on disk, and there is no public URL. The integrations below are in the code and turn on when the matching settings are present.

**Object storage (DigitalOcean Spaces).** `ecommerce_app/app/spaces.py` talks to Spaces with the S3-compatible API in `boto3`. A receipt is a private text object at `orders/order-<id>.txt`. The upload runs only when `SPACES_KEY`, `SPACES_SECRET`, `SPACES_BUCKET`, and `SPACES_REGION` are all set. `SPACES_ENDPOINT` can override the regional URL. If those values are blank, or the upload fails, the same file is written under `ecommerce_app/instance/receipts/` and the order is still saved. A later download tries Spaces first and then the local file. The order page says “DigitalOcean Spaces” or “local storage.”

**Managed database (Postgres).** SQLAlchemy uses `DATABASE_URL`. The default is a SQLite file, `sqlite:///ecommerce.db`, which is what local runs and the tests use. Setting `DATABASE_URL` to a Postgres URL, with `psycopg2`, points the same models at a hosted database. Tables are created on startup with `db.create_all()` when the app is not under test. There is no Alembic migration history in the repository.

**Container image.** `ecommerce_app/Dockerfile` is `python:3.11-slim` and starts with `python run.py`, the same command as a local run. GitHub Actions builds that image on every push and pull request to `main` and does not push it to a registry (`.github/workflows/docker-build.yml`). A Droplet or App Platform can run the image. The SQLite file inside the container disappears when the container is removed, so a cloud run should set `DATABASE_URL` to Postgres and mount nothing for the catalog database. Receipts still belong in Spaces, not in the container filesystem.

**Continuous integration.** `.github/workflows/test.yml` checks out the repo on Ubuntu, installs the requirements, and runs pytest on Python 3.11 for every push and pull request to `main`.

**Health check for a platform or balancer.** `GET /health` is public and returns `status`, `uptime_seconds`, and `requests`. It does not include paths or failed sign-ins. A host can call that URL to decide whether the process is up. `SESSION_COOKIE_SECURE=true` is the switch for a site that sits behind HTTPS.

**What this is not.** Checkout does not call a payment service. GitHub Pages cannot run Flask, so this repository has no live site. The monitor keeps counts in process memory and does not send them to a metrics service. The program in `load_balancing/` is a local round-robin lesson: four copies of one page, a lock, and a skip when a target does not answer. It does not create machines, and it does not share the shop database.

## Additional built-in features

These sit on top of the catalog and the saved order.

- A shopper can check out without an account. The order follows the email they type. Signing in later with that email shows the earlier orders. A different account cannot open them.
- Checkout saves the order and then redirects. Refreshing the confirmation page does not place a second order.
- The cart rejects a quantity of 0, refuses an out-of-stock catalog item, and caps one product at 20.
- The shop page filters by category. Each product has its own page.
- Inventory is a separate list. Signed-in users can add rows in the browser. The JSON API at `/products` lists products publicly and requires a login to create, update, or delete. The public catalog does not read those rows.
- Staff can filter orders by status and move one through placed, processing, shipped, delivered, or cancelled.
- The receipt download is limited to someone allowed to see that order.
- Register, login, and logout exist as browser pages and as JSON endpoints.
- Passwords are stored as hashes. Session cookies are HTTP-only with `SameSite=Lax`. Responses send `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and `Content-Security-Policy: default-src 'self'`. Request bodies are limited to 16 MB.
- A failed sign-in increments a counter. The password and the attempted email are not stored. Three failures show a warning on the staff monitor.
- `/ui/monitor` shows uptime, request totals, client errors, server errors, failed sign-ins, and the latest 15 requests. Static files are skipped. The same line is written to the application log. Counts reset when the process exits.

## Challenges Encountered

**Checkout used to forget the order.** The first checkout cleared the cart and showed a confirmation. Nothing was saved. Saving `Order` and `OrderItem` rows fixed that, and the confirmation is a redirect so a refresh does not place a second order.

**Two product lists.** The public shop uses the hardcoded catalog. Inventory uses the database. The storefront still has products on an empty database. The cart does not sell inventory items. A later version would use one catalog.

**Guest orders.** A shopper does not have to log in to check out. The order is tied to the email they type. Logging in with that email later shows the order. Logging in as someone else does not. The browser session can still reopen an order it just placed, which is what the confirmation page needs.

**Spaces is optional.** A local run often has no Spaces keys. The storage code tries Spaces when the settings are present and otherwise writes the file locally. A failed upload also falls back to local storage, so the order is still saved. The order page says “local storage” or “DigitalOcean Spaces” so it is obvious which one ran.

**GitHub Pages cannot host this app.** Pages serves static files. Login, the cart, checkout, and the database need a running Python process. A live site needs a host that runs Flask, such as a DigitalOcean Droplet or App Platform, with the same environment variables as `.env`. There is no public URL for this submission.

**The load balancer is not the cloud.** Round-robin in one Python process shows the idea, and skipping a dead target keeps a stopped app from breaking the page. It does not add machines or share a database. Four processes also cannot share one SQLite file safely, which is why the demo page does not use the shop database.

**Port 5000 is shared.** The shop, Docker, and `app1` all default to port 5000. Starting the demo while the shop is running makes that address show the demo page instead of the store. Stop one before starting the other.

**Staff access is easy to misconfigure.** Only `ADMIN_EMAIL` marks an account as staff, and it is applied at registration or login. Setting it in `.env` does nothing until the process is restarted and that user logs in.

**The monitor resets when the process stops.** Counts are stored in the running process. That avoids sending request paths to another service. A restart starts a fresh set of counters. Staff have to look at `/ui/monitor` while that process is still up.

**Narrow screens clipped the header.** At a 390-pixel width the navigation sat on one line and the last link ran into the edge of the window. The cart table was also tight. The fix puts the links on their own row under 800 pixels, lets the quantity form wrap, and lets the footer wrap. Desktop layout is unchanged.

## System Configuration

The shop is one Python process. The browser talks to Flask. The session holds the cart. Orders and accounts go to SQLite, or to Postgres when `DATABASE_URL` is set. Receipts go to DigitalOcean Spaces or to a folder on disk. The staff monitor stays in the process memory. The load balancer is a separate set of processes and is not on this path.

```mermaid
flowchart LR
  shopper[Shopper browser] --> flask[Flask shop]
  flask --> cart[Session cart]
  flask --> db[SQLite or Postgres]
  flask --> receipt[Receipt file]
  receipt --> spaces[Spaces or local disk]
  staff[Staff browser] --> flask
  flask --> monitor[In-memory monitor]
```

| Piece | Choice |
| --- | --- |
| Language | Python 3.11 in CI and Docker. Local development used the project virtual environment. |
| Web framework | Flask, with an application factory and blueprints for auth, products, and pages |
| Data | SQLite by default. Postgres through `DATABASE_URL` and `psycopg2` |
| Sessions | Flask signed cookie. Cart and guest order access live in the session |
| Object storage | DigitalOcean Spaces through the S3-compatible API in `boto3` |
| Tests | pytest. GitHub Actions on every push to `main` |
| Container | `ecommerce_app/Dockerfile`, Python 3.11, port 5000 |
| Load balancer demo | Flask plus `requests`, ports 5000–5003 and 8000 |

Copy `ecommerce_app/.env.example` to `ecommerce_app/.env`. The application reads it on startup. Do not commit `.env`.

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Signs the session cookie. Use a long random value outside local development. |
| `DATABASE_URL` | SQLAlchemy database URL. The default is `sqlite:///ecommerce.db`. |
| `PORT` | Port for `python run.py`. Default `5000`. |
| `SESSION_COOKIE_SECURE` | `true` only when the site is on HTTPS. Leave `false` for local HTTP. |
| `ADMIN_EMAIL` | Account that can see every order, change status, and open `/ui/monitor`. |
| `SPACES_KEY` | Spaces access key. Leave blank to store receipts on the app server. |
| `SPACES_SECRET` | Spaces secret key. |
| `SPACES_BUCKET` | Bucket name. |
| `SPACES_REGION` | Region, such as `nyc3`. |
| `SPACES_ENDPOINT` | Optional full endpoint. Overrides the region URL. |
| `RECEIPT_DIR` | Optional folder for local receipts. Default is `ecommerce_app/instance/receipts`. |

Tables are created on startup when the app is not in test mode. Tests use an in-memory SQLite database.

From the repository root:

```bash
cd ecommerce_app
python3 -m venv ../venv
source ../venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000/ui. Health is http://127.0.0.1:5000/health.

Docker:

```bash
docker build -t tiki-surf-shop ./ecommerce_app
docker run --rm -p 5000:5000 --env-file ecommerce_app/.env tiki-surf-shop
```

The SQLite file inside the container disappears when the container is removed unless a volume is mounted.

The load balancer, from `load_balancing`, needs five terminals: `app1` through `app4`, then `load_balancer.py`. Stop those processes before starting the shop.

AI was used to fine-tune the application code, the monitor, and these notes.

## Testing and Debugging

### Automated tests

```bash
cd ecommerce_app
../venv/bin/python -m pytest -q tests/
```

The suite passed 28 tests. It covers registration and login rules, the product API, the catalog and cart, checkout, who can see an order, the Spaces fallback, and the staff monitor. GitHub Actions (`.github/workflows/test.yml`) installs the requirements on Python 3.11 and runs that suite on every push and pull request to `main`. The run prints `datetime.utcnow()` deprecation warnings when an order timestamp is set. The orders still save. `.github/workflows/docker-build.yml` builds the image and does not push it.

### Walkthrough on 1 December 2026

The shop was started locally and used the way a shopper and a staff member would use it. Twenty-five checks passed and none failed.

| Check | Result |
| --- | --- |
| Home, shop, and a product page load | Pass |
| Quantity 0 is rejected. A real quantity is added | Pass |
| Checkout email `abc123` is rejected | Pass |
| A valid name and email save the order and redirect | Pass |
| The receipt downloads and names local storage | Pass |
| Register rejects `abc123` and a short password | Pass |
| A wrong password shows “Invalid credentials” | Pass |
| The shopper sees their own order | Pass |
| A different account cannot open that order | Pass |
| Staff can open the monitor. A shopper cannot | Pass |
| Staff can mark the order shipped and add an inventory product | Pass |

Pages came back in about 0.002 seconds on this machine. The stylesheet is under 10 KB. Product pictures are emoji, not image files, so there was nothing large to compress. A slow-network test was not required for a page that is one HTML response and one small stylesheet.

Chrome was used for the screenshots at 1280, 820, and 390 pixel widths. Firefox and Edge are not installed on this Mac. Safari is installed. The layout uses flex, grid, and one media query, which Safari supports. `backdrop-filter` on the header is also supported in current Safari. The automated captures themselves were taken in Chrome.

A classmate did not review the site in this pass. The walkthrough above is the stand-in: one session as the shopper who checked out, and a second session as staff.

### Screenshots

Home, desktop width:

![Home page](ecommerce_app/screenshots/03-home.png)

Product listing:

![Shop page](ecommerce_app/screenshots/04-shop.png)

Cart with two items:

![Cart](ecommerce_app/screenshots/05-cart.png)

Order confirmation. The receipt is in local storage because Spaces keys are not set:

![Order confirmed](ecommerce_app/screenshots/06-order-confirmed.png)

The shopper’s order list after login:

![Orders](ecommerce_app/screenshots/07-orders.png)

Staff monitor while the process was running:

![Monitor](ecommerce_app/screenshots/08-monitor.png)

Home at a phone width, after the navigation wrap fix:

![Home on a narrow screen](ecommerce_app/screenshots/09-home-mobile.png)

Cart at a phone width. The summary stacks under the items:

![Cart on a narrow screen](ecommerce_app/screenshots/10-cart-mobile.png)

Shop at a tablet width. Cards sit two across:

![Shop on a tablet width](ecommerce_app/screenshots/11-shop-tablet.png)

## Layout

```text
ecommerce_app/
  run.py                 starts the shop
  config.py              environment settings
  app/catalog.py         public product list
  app/models.py          users, products, orders
  app/orders.py          place an order and enforce who can see it
  app/spaces.py          DigitalOcean Spaces or local receipt files
  app/monitor.py         in-memory request and failed-sign-in counters
  app/routes/            auth, product API, and browser pages
  app/templates/         Tiki Surf Shop pages, including the staff monitor
  app/static/css/        layout, including the narrow-screen rules
  screenshots/           browser captures from the final test pass
  tests/                 auth, products, shop, orders, and monitor
load_balancing/
  load_balancer.py       round-robin proxy on port 8000
  app1/ … app4/          backend copies
  screenshots/           pool and request captures
PRESENTATION.md          five slides, also saved as .pptx and .pdf
```
