# Order Tracker (Sipariş Takip)

[Türkçe](README.md) | **English**

[![Tests](https://github.com/Mertixd/siparis_takip/actions/workflows/test.yml/badge.svg)](https://github.com/Mertixd/siparis_takip/actions/workflows/test.yml)

Brings orders from four marketplaces onto one screen and flags the ones that are about to ship late, **before** they are late.

![Order list with late orders in red and urgent ones in yellow](docs/ekran.png)

A late shipment costs an online seller twice: a marketplace penalty and an unhappy customer. The headline on the page reads: "3 orders must ship today, 2 are late." The interface, code comments and [requirements document](docs/ihtiyac-belgesi.md) are in Turkish.

## Run it locally

You only need [Docker Desktop](https://www.docker.com/products/docker-desktop/).

1. Copy `.env.example` to `.env` and change the password in it (first time only).
2. Start the app:

   ```
   docker compose up --build
   ```

3. Open http://localhost:8000.

Run the tests with `docker compose run --rm test`.

## How a change reaches the site

![Architecture: code passes GitHub Actions and reaches the server on AWS](docs/architecture-en.png)

1. A push to `main` starts GitHub Actions: linting, 43 tests, then a trial run with Docker.
2. If everything passes, the Docker image goes to Amazon ECR.
3. The EC2 server pulls the new image and starts it. If the new version does not start, the script goes back to the previous one.

![Tests, Docker trial run and deployment, all green](docs/yayin.png)

The first deployment, on 29 December 2026, took 3 minutes 46 seconds from tests to live site. The server is not kept running, to avoid cost, so the address in the screenshot may be offline.

## Decisions

| Decision | Why |
| --- | --- |
| Terraform for all 22 AWS resources | The whole setup can be created and removed with one command |
| OIDC between GitHub and AWS | No AWS keys are stored in GitHub |
| No SSH port, a single allowed deploy command | GitHub can deploy to the server but cannot run anything else on it |
| The server checks its own public address every minute | If the site is down for 3 minutes, CloudWatch raises an alarm and sends an email |
| Delay rule kept in one file (`app/gecikme.py`) | Easy to test and change without touching the database or the page |

![CloudWatch alarm: red while the site was down, green once it was up](docs/alarm.png)

**Tools:** Python (Flask), PostgreSQL, Docker, GitHub Actions, Terraform, AWS (EC2, ECR, S3, CloudWatch, IAM), Caddy

## Notes

- All orders are made up. Shipping deadlines are sample values, not the marketplaces' real rules.
- Rollback and the nightly backup are written but have not been tested live on AWS yet.
- The code was written with the help of AI (Claude).
