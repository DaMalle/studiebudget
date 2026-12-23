# studiebudget

```mermaid
flowchart TD
    Browser[Browser / HTMX] --> Caddy

    Caddy --> App

    subgraph App[FastAPI Application]
        Auth[Authentication]
        Core[Shared Core]
        Features[Feature Modules]

        Features --> Dashboard
        Features --> Budget
        Features --> Goals
        Features --> Investments
        Features --> MealPrep[Meal Prep]
        Features --> Tasks
    end

    Auth --> Keycloak
    Caddy --> Keycloak
    Keycloak --> PostgreSQL
```
