# Day 13 — ReelRadar Multi-Service Architecture

## 1. Objective

Decompose the ReelRadar application into independently deployable
Movie and Watchlist services while preserving the existing user
experience and Kubernetes environments.

This is a pragmatic two-service decomposition designed to demonstrate
service boundaries, containerization, internal service communication,
and Kubernetes deployment.

## 2. Architecture

The application consists of:

- Frontend: serves the browser interface.
- Movie Service: owns movie catalogue, search, genre filtering,
  and movie details.
- Watchlist Service: manages session-specific watchlists.
- PostgreSQL: shared database used by the application services.
- Nginx: reverse proxy that exposes a same-origin API interface.
- Kubernetes: runs the services in the dev, staging, and prod namespaces.
- Helm: packages and configures Kubernetes resources.
- Argo CD: reconciles the development environment from Git.

### Request flow

Browser
  |
  v
Nginx / Frontend
  |
  +---- /api/movies ------> Movie Service :5001
  |
  +---- /api/watchlist ---> Watchlist Service :5002
                                  |
                                  v
                              Movie Service
                                  |
                                  v
                              PostgreSQL

## 3. Service Responsibilities

### Movie Service

Responsibilities:

- List movies.
- Search movies by title.
- Filter movies by genre.
- Return movie details.
- Provide a health endpoint that checks database connectivity.

API endpoints:

- GET /health
- GET /api/movies
- GET /api/movies/<id>

### Watchlist Service

Responsibilities:

- Add a movie to the current session's watchlist.
- List movies in the current session's watchlist.
- Remove a movie from the current session's watchlist.
- Validate movie IDs through the Movie Service.
- Provide a health endpoint.

API endpoints:

- GET /health
- GET /api/watchlist
- POST /api/watchlist/<movie_id>
- DELETE /api/watchlist/<movie_id>

Watchlist ownership is based on the browser session ID.

## 4. Service Communication

The Watchlist Service communicates with the Movie Service over
HTTP using its internal Kubernetes service address:

http://movie-service:5001

The frontend communicates through Nginx using the same-origin
/api/ routes.

This avoids exposing individual backend services directly to
the browser.

## 5. Database Design

Both services currently use the existing PostgreSQL database.

The Movie Service maps the existing movies table.

The Watchlist Service maps the existing watchlist table.

The existing database schema was preserved. No separate database
was introduced for either service.

This is an intentional time-boxed design. It demonstrates
independent application services, but it is not full database
ownership isolation. Shared database access remains a coupling
that could be addressed in a future architecture iteration.

## 6. Containerization

Separate Docker images were created:

- reelradar-movie-service:day13
- reelradar-watchlist-service:day13
- reelradar-frontend:day13

The service containers use Python 3.12 slim images and run as
a non-root application user.

The images were loaded into the local kind cluster for deployment.

## 7. Kubernetes and Helm

The Movie and Watchlist Services are deployed independently
using Kubernetes Deployments and ClusterIP Services.

Internal service ports:

- Movie Service: 5001
- Watchlist Service: 5002

Both services use health probes and the existing Kubernetes
database credentials Secret.

The existing backend Deployment was retained during migration
as a fallback.

Helm configuration supports:

- dev
- staging
- prod

The configured replica counts are:

| Environment | Movie Service | Watchlist Service |
|-------------|---------------|-------------------|
| dev         | 1             | 1                 |
| staging     | 2             | 2                 |
| prod        | 2             | 2                 |

The services reuse the existing PostgreSQL deployment and
persistent volume in each environment.

## 8. Testing and Verification

### Automated tests

- Movie Service: 6 tests passed.
- Watchlist Service: 7 tests passed.
- Existing application test suite: 22 tests passed.
- JavaScript syntax check passed.
- Helm lint passed.

### Docker integration

The services were tested together using a disposable PostgreSQL
container and a Docker network.

Nginx successfully routed requests to both services.

The following API operations were verified:

- Movie catalogue retrieval.
- Movie detail retrieval.
- Watchlist creation.
- Duplicate watchlist addition.
- Watchlist retrieval.
- Watchlist removal.

### Kubernetes integration

The services were deployed in the dev namespace in kind.

The frontend was accessed through a Kubernetes port-forward:

http://localhost:8090

Verified browser flows:

- Movie catalogue displays seeded movies.
- Search returns matching movies.
- Genre filtering works.
- Movie detail pages render.
- Movies can be added to the watchlist.
- Watchlist displays added movies.
- Movies can be removed from the watchlist.
- Empty-watchlist state renders correctly.

### Session isolation

Two separate cookie jars were used to simulate independent
browser sessions.

Session A:
- Added The Last Horizon.
- Retrieved a watchlist containing one movie.

Session B:
- Retrieved an empty watchlist.

Session A then removed the movie and its watchlist returned
to an empty state.

This verified session-level watchlist isolation.

## 9. GitOps Deployment

The development Argo CD Application was updated to track:

feat/day-13-microservices

The staging and production Applications continue tracking:

feat/day-12-argocd

The development application reconciled successfully after
the source revision change.

The staging and production configurations were not changed
as part of this development rollout.

## 10. Known Limitations

- This implementation contains two extracted services, not
  a complete six-service architecture.
- Both services share PostgreSQL and are not independently
  database-owned.
- The legacy backend remains deployed as a migration fallback.
- kind is a local Kubernetes learning environment, not Amazon EKS.
- The deployment does not represent a production-grade
  multi-region or highly available architecture.
- The local environment does not establish real AWS infrastructure.

## 11. Day 13 Outcome

The ReelRadar application now demonstrates a working
two-service architecture.

The Movie and Watchlist Services build independently,
run in separate containers, communicate over HTTP, and
are deployed as separate Kubernetes workloads.

The frontend continues to use a same-origin API interface,
and the end-to-end user workflows have been verified.

Day 13 acceptance checks are complete.
