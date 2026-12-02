# Tiki Surf Shop — Final presentation

Sumir Saini · Managing Web Applications

The same five slides are in `PRESENTATION.pptx` and `PRESENTATION.pdf`.

## Slide 1 — Problem, customer, and value

**Problem.** An independent shop cannot afford a site that drops a sale, goes down, or leaves orders and passwords exposed.

- A cart can take the sale and then forget it when the session ends.
- One process is a single point of failure, with no view of whether the site is healthy.
- Staff have no warning when someone keeps trying the wrong password.

**Ideal customer.** The owner of an independent surf shop, with one employee, selling boards and accessories to local surfers. The owner relies on the site during the day: pages have to load quickly, checkout has to stay up, and customer orders have to stay private. A one-time buyer can purchase without logging in. A repeat customer can come back, sign in with the same email, and see earlier orders. Only the owner’s staff account should see every order.

**Value.** The shop is built to be fast, reliable, and secure.

- Pages are small and server-rendered, so they load quickly.
- The order and the receipt remain after the cart is cleared.
- Passwords are hashed, and only staff can open every order and the monitor.
- A second copy can take traffic if one process stops.

## Slide 2 — Methods and features

**Methods**

- The app factory is the function that builds Flask. Blueprints group the routes. The cart lives in the session.
- A hash stands in for the password and cannot be reversed. HTTP-only hides the cookie from page scripts.
- SQLite is the local file database. `DATABASE_URL` points the same app at Postgres.
- pytest runs the tests here. GitHub Actions reruns them on every push, on Python 3.11.
- Docker packs the app into an image that starts with the same `python run.py` command.
- Spaces is file storage for the receipt. The upload runs only when the keys are set.

**Features**

- Public catalog with category filters, product pages, and a cart capped at 20 of one item
- Checkout saves the order and redirects, so a refresh does not place a second order
- A customer sees orders for their email. The staff account sees every order and sets the status
- Each order writes a receipt to Spaces, or to a local file when Spaces is not configured
- `/ui/monitor` shows uptime, request counts, errors, and failed sign-ins for the staff account
- A load balancer sends each visit to the next of four page copies.

## Slide 3 — Code review, challenges, and solutions

**What holds up**

- A wrong password increments a counter. The password itself is not stored in the monitor
- Order status changes and the monitor page require the staff account named by `ADMIN_EMAIL`
- If the Spaces upload fails, the order is still saved and the receipt is written locally

**Challenge and the fix**

| Challenge | Solution |
| --- | --- |
| Checkout confirmed the sale and then forgot it | Save `Order` and `OrderItem` rows, then redirect to the confirmation |
| The public catalog and the inventory table are two lists | The storefront still has products on an empty database. One shared catalog is future work |
| Guests can check out | The order is tied to the email they type. That account can open it later |
| The shop and the load-balancer demo both want port 5000 | Stop one before starting the other |
| Monitor counts disappear when the process stops | Counts stay in memory on purpose, so request paths are not sent to another service |
| The balancer does not add machines | It shows round-robin and skips a dead target. A cloud host would start the extra copies |

AI was used to fine-tune the application code and these notes.

## Slide 4 — Configuration and the test run

Copy `ecommerce_app/.env.example` to `.env`. The settings that change behavior are `SECRET_KEY`, `DATABASE_URL`, `PORT`, `ADMIN_EMAIL`, and the Spaces key, secret, bucket, and region. `.env` is not committed.

The shop suite passed 28 tests, covering accounts, the catalog and cart, orders, the Spaces fallback, and the monitor. GitHub Actions runs that suite on every push to `main`.

There is no public live URL. GitHub Pages serves files, and this shop needs a running Python process. A host such as a DigitalOcean Droplet or App Platform can run `python run.py` with the same variables.

The staff monitor, captured in a local browser, is `ecommerce_app/screenshots/01-monitor.png`. The storefront is `ecommerce_app/screenshots/02-shop-home.png`.

## Slide 5 — How a request moves

```mermaid
flowchart LR
  shopper[Shopper] --> shop[Flask shop]
  shop --> cart[Session cart]
  shop --> orders[Saved order]
  orders --> db[SQLite or Postgres]
  orders --> receipt[Receipt file]
  receipt --> spaces[Spaces or local disk]
  staff[Staff] --> monitor[In-memory monitor]
  browser[Browser] --> balancer[Balancer :8000]
  balancer --> copies[app1 to app4]
```

The shop is the product. The balancer is a separate lesson: one entry point, four copies, next healthy target each time. The two programs do not share a database, and they should not run on port 5000 at the same time.
