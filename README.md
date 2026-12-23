# Studiebudget

A modular personal management application for budgeting, investments, goals, tasks and meal planning.

## Technology stack

| Component | Technology | Responsibility |
|---|---|---|
| Application | Python / FastAPI | Application functionality |
| Templates | Jinja2 | Server-side HTML rendering |
| Interactivity | HTMX | Dynamic frontend interactions |
| Styling | CSS | User interface styling |
| Identity provider | Keycloak 26.4 | Authentication and identity management |
| Session store | Redis 7 | Application sessions |
| Identity database | PostgreSQL 17 | Keycloak persistence |
| Reverse proxy | Caddy 2 | HTTP routing |
| Infrastructure | Docker Compose | Container orchestration |

## Architecture

Studiebudget follows a feature-based modular monolith architecture with separate infrastructure services for authentication, session management and reverse proxying.

```mermaid
flowchart TD
    Browser[Browser] -->|HTTP :8080| Caddy

    subgraph Frontend[Frontend network]
        Caddy[Caddy]
        App[FastAPI application]
        Keycloak[Keycloak]

        Caddy -->|Application routes| App
        Caddy -->|/auth and /auth/*| Keycloak
        App -.->|OIDC| Keycloak
    end

    subgraph Backend[Internal backend network]
        Redis[(Redis)]
        PostgreSQL[(PostgreSQL)]
    end

    App -->|Sessions| Redis
    Keycloak -->|Identity persistence| PostgreSQL
```

### Architecture principles

- Maintain a modular monolith rather than independent microservices.
- Organize application functionality by feature.
- Centralize authentication and session management.
- Keep shared infrastructure separate from feature-specific functionality.
- Prefer server-rendered HTML and HTMX over client-side application frameworks.
- Minimize unnecessary JavaScript and dependencies.
- Introduce abstractions only when justified by actual requirements.
- Keep internal infrastructure services inaccessible directly from outside the Docker environment.

## Project structure

```text
.
├── app/
│   ├── auth/
│   ├── core/
│   ├── features/
│   │   ├── budget/
│   │   ├── dashboard/
│   │   ├── goals/
│   │   ├── investments/
│   │   ├── meal_prep/
│   │   └── tasks/
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── vendor/
│   ├── templates/
│   │   └── components/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── data/
│   └── postgres/
├── reference/
│   └── previous/
├── themes/
│   └── studiebudget/
├── Caddyfile
├── compose.yaml
└── README.md
```

## Application architecture

### Application entry point

`app/main.py` is the application entry point.

Application initialization, middleware configuration and router registration should be managed centrally.

### Authentication

`app/auth/` contains authentication and security functionality.

| File | Intended responsibility |
|---|---|
| `csrf.py` | CSRF protection |
| `dependencies.py` | Authentication dependencies |
| `oauth.py` | OAuth and OpenID Connect integration |
| `router.py` | Authentication endpoints |
| `sessions.py` | Application session management |

Keycloak manages user identities and authentication. Redis provides application session storage.

Authentication and session handling should remain independent of individual application features.

### Shared core

`app/core/` contains shared application infrastructure.

| File | Intended responsibility |
|---|---|
| `config.py` | Application configuration |
| `frontend.py` | Shared frontend functionality |
| `pages.py` | Shared page functionality |
| `templates.py` | Template configuration and loading |

The core should not contain feature-specific business logic.

### Feature modules

`app/features/` contains the application's functional modules.

| Feature | Responsibility |
|---|---|
| Dashboard | Application overview |
| Budget | Budgeting and personal finances |
| Goals | Personal goals and progress |
| Investments | Investment management |
| Meal prep | Meal planning |
| Tasks | Task management |

Each feature owns its routes, templates and feature-specific functionality.

A minimal feature follows this structure:

```text
feature_name/
├── __init__.py
├── router.py
└── templates/
    └── feature_name/
        └── index.html
```

As functionality grows, additional modules may be introduced:

| Module | Responsibility |
|---|---|
| `service.py` | Business logic |
| `repository.py` | Data access |
| `models.py` | Domain or database models |
| `schemas.py` | Data validation |

These modules should only be created when needed.

### Dependency direction

Feature modules may depend on shared core and authentication functionality.

Shared core and authentication modules should not depend on individual features.

```mermaid
flowchart TD
    Main[main.py] --> Features
    Main --> Core
    Main --> Auth

    Features --> Core
    Features --> Auth
    Auth --> Core
```

Direct dependencies between features should be minimized.

## Frontend architecture

The frontend is based on server-rendered HTML and HTMX.

### Shared templates

`app/templates/` contains shared layouts and reusable components.

- `base.html`: Shared application layout.
- `components/header.html`: Application header.
- `components/sidebar.html`: Application navigation.
- `index.html`: Shared entry template.

### Feature templates

Feature-specific templates are stored inside their respective feature modules.

Templates are namespaced by feature to avoid naming collisions.

### Static assets

| Directory | Responsibility |
|---|---|
| `app/static/css/` | Shared stylesheets |
| `app/static/js/` | Shared JavaScript |
| `app/static/vendor/` | Third-party frontend dependencies |

HTMX is distributed locally through the vendor directory.

JavaScript should supplement server-rendered functionality rather than duplicate application logic.

## Infrastructure

All infrastructure services are managed through Docker Compose.

### Services

| Service | Image | Container port | Storage |
|---|---|---|---|
| Caddy | `caddy:2-alpine` | 80 | Named volumes |
| Application | Local Dockerfile | 8000 | Not configured |
| Keycloak | `quay.io/keycloak/keycloak:26.4` | 8080 | PostgreSQL |
| PostgreSQL | `postgres:17-alpine` | 5432 | Bind mount |
| Redis | `redis:7-alpine` | 6379 | Ephemeral |

Only Caddy publishes a port to the host.

### Reverse proxy

Caddy is the entry point for incoming HTTP traffic.

Host port `8080` maps to Caddy's container port `80`.

| Request path | Destination |
|---|---|
| `/auth` | Keycloak |
| `/auth/*` | Keycloak |
| All other paths | Application |

Caddy provides response compression using gzip and Zstandard.

Automatic HTTPS is currently disabled.

### Docker networks

Two networks separate externally reachable services from internal infrastructure.

| Service | Frontend | Backend |
|---|---|---|
| Caddy | Yes | No |
| Application | Yes | Yes |
| Keycloak | Yes | Yes |
| PostgreSQL | No | Yes |
| Redis | No | Yes |

The backend network is configured as internal.

PostgreSQL and Redis do not publish ports to the host.

### Service dependencies

- The application waits for Redis to become healthy.
- Keycloak waits for PostgreSQL to become healthy.
- Redis health is checked using `redis-cli ping`.
- PostgreSQL health is checked using `pg_isready`.

## Authentication and session architecture

Keycloak is responsible for identity management and user authentication.

The application integrates with Keycloak through OAuth/OpenID Connect and manages application sessions using Redis.

### Keycloak

Keycloak is exposed through Caddy under `/auth`.

Its public hostname is configured using `BASE_URL`.

A custom authentication theme is available in:

```text
themes/studiebudget/login/
```

The theme contains styling, theme configuration and Danish translations.

### Redis

Redis is dedicated to application session storage.

The application connects using:

```text
redis://redis:6379/0
```

Redis persistence is intentionally disabled:

- RDB snapshots are disabled.
- Append-only file persistence is disabled.
- No persistent volume is configured.

Application sessions stored in Redis are lost when the Redis process restarts.

Redis must not be used as the primary storage for persistent application data under the current configuration.

### PostgreSQL

PostgreSQL is dedicated to Keycloak persistence.

| Setting | Value |
|---|---|
| Database | `keycloak` |
| Database user | `keycloak` |
| Internal hostname | `postgres` |
| Port | 5432 |
| Persistent storage | `./data/postgres` |

The application currently has no dedicated persistent database configured.

Future persistent application data should be stored separately from Keycloak-managed data.

## Configuration

Configuration is supplied through environment variables.

| Variable | Purpose |
|---|---|
| `APP_ENV` | Application environment; defaults to production |
| `BASE_URL` | Public application URL |
| `SESSION_SECRET` | Application session secret |
| `KEYCLOAK_REALM` | Keycloak realm |
| `KEYCLOAK_CLIENT_ID` | Application client identifier |
| `KEYCLOAK_CLIENT_SECRET` | Application client secret |
| `ADMIN_PASSWORD` | Keycloak bootstrap administrator password |
| `DB_PASSWORD` | Keycloak database password |
| `REDIS_URL` | Internal Redis connection URL |

`REDIS_URL` is defined directly in Docker Compose.

Secrets must not be committed to version control.

## Persistent data

| Storage | Purpose |
|---|---|
| `./data/postgres` | Keycloak database files |
| `caddy_data` | Caddy runtime data |
| `caddy_config` | Caddy configuration storage |

Redis session data is ephemeral.

Persistent database files must be excluded from version control and included in an appropriate backup strategy.

## Development and operation

### Requirements

- Docker
- Docker Compose
- Git

### Start services

```bash
docker compose up -d --build
```

### Stop services

```bash
docker compose down
```

### Check service status

```bash
docker compose ps
```

### View logs

```bash
docker compose logs -f
```

### View application logs

```bash
docker compose logs -f app
```

### Rebuild the application

```bash
docker compose up -d --build app
```

### Validate Docker Compose configuration

```bash
docker compose config --quiet
```

## Security

The architecture separates identity management, application sessions and internal database services.

Security requirements:

- Centralize authentication and authorization.
- Protect state-changing requests against CSRF.
- Validate incoming application data.
- Keep credentials outside version control.
- Restrict direct access to infrastructure services.
- Use HTTPS for production traffic.
- Configure appropriate session expiration and cookie security.
- Maintain backups of persistent identity data.

### Current deployment limitations

The current infrastructure contains development-oriented settings:

- Keycloak runs using `start-dev`.
- Keycloak theme caching is disabled.
- Caddy automatic HTTPS is disabled.

These settings must be reviewed before exposing the application publicly as a production service.

## Legacy references

`reference/previous/` contains templates from previous implementations.

This directory is retained temporarily for migration and comparison and is not intended to form part of the active application architecture.

Useful functionality should be migrated into the appropriate feature module before obsolete references are removed.

## Documentation conventions

This README is the primary architectural reference.

It should be updated alongside changes to:

- Application structure and dependencies.
- Infrastructure and service configuration.
- Authentication and session management.
- Data storage and persistence.
- Feature organization.
- Development and deployment procedures.

Documentation should distinguish existing implementation from planned architectural changes.
