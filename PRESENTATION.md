# Tiki Surf Shop — Final presentation

Sumir Saini · Managing Web Applications

The same five slides are in `PRESENTATION.pptx` and `PRESENTATION.pdf`.

## Slide 1 — Problem, customer, and value

**Problem.** An independent shop cannot afford a site that drops a sale, goes down, or leaves orders and passwords exposed.

- A cart can take the sale and then forget it when the session ends.
- One process is a single point of failure, with no view of whether the site is healthy.
- Staff have no warning when someone keeps trying the wrong password.

**Ideal customer.** The owner of an independent surf shop, with one employee, selling boards and accessories to local surfers.

- Fast: the pages have to answer quickly during the day.
- Reliable: a sale has to stay even if one process stops.
- Secure: passwords stay hashed, and only staff see every order.
- A one-time buyer can purchase without logging in.
- A repeat customer can come back with the same email and see earlier orders.

**Value.**

- Fast: pages are small and server-rendered, so they load quickly.
- Reliable: the order and the receipt remain after checkout, and a second copy can take traffic if one process stops.
- Secure: passwords are hashed, and only staff can open every order and the monitor.

## Slide 2 — Methods and features

**How it is built**

- The app factory builds Flask. Blueprints group the routes. The cart lives in the session.
- Passwords are hashes. HTTP-only cookies and security headers go out with every response.
- SQLite is local. `DATABASE_URL` points the same models at hosted Postgres.
- GitHub Actions runs the tests on Python 3.11 and builds the Docker image. The image is not published.
- The image starts with `python run.py`, the same command a Droplet or App Platform would run.
- Spaces stores a private receipt when the keys are set. Otherwise the file stays on the server.

**What a shopper and the staff get**

- Catalog, filters, and a cart capped at 20. A quantity of 0 is refused.
- A guest can check out. The order follows that email after they sign in.
- Checkout saves the order, then redirects, so a refresh does not place a second order.
- Staff set the status. The receipt download is limited to that order.
- `/health` is public. The monitor is staff-only and does not store the password.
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

## Slide 4 — Cloud integration and the test run

- Spaces keeps a private receipt. Blank keys, or a failed upload, leave the file on the server.
- `DATABASE_URL` points the same models at Postgres. Local runs and tests stay on SQLite.
- GitHub Actions builds the Docker image on every push and does not publish it.
- `/health` returns status, uptime, and the request total. Paths stay off that response.
- 28 tests passed. There is no public URL, and checkout does not charge a card.

Copy `ecommerce_app/.env.example` to `.env`. The settings that change behavior are `SECRET_KEY`, `DATABASE_URL`, `PORT`, `ADMIN_EMAIL`, and the Spaces key, secret, bucket, and region. `.env` is not committed.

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
