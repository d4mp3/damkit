# Where frameworks register entry points

Under inversion of control, search for the registration, not for `main`. Each row lists where the
framework collects entry points and what hides them from a plain grep.

| Stack | Look at | Easy to miss |
|---|---|---|
| Django | `ROOT_URLCONF` → `urls.py` chain (`include()`), `INSTALLED_APPS`, `MIDDLEWARE`, `*/management/commands/*.py`, `signals.py` and `AppConfig.ready()`, `admin.py` | DRF routers generate routes from viewsets (`router.register`); admin actions; signals connected in `ready()`; `CELERY_BEAT_SCHEDULE` or `django_celery_beat` rows in the database |
| FastAPI / Starlette | `app = FastAPI()`, every `include_router(..., prefix=)`, `@app.on_event`/`lifespan`, `Depends()` chains, `add_middleware` | the full path is prefix + router prefix + route; dependencies run code before the handler; background tasks |
| Flask | `app.register_blueprint`, `@app.cli.command`, `before_request`/`after_request` | blueprints registered in an app factory (`create_app`) |
| Celery / RQ / Dramatiq | `@shared_task`/`@app.task`, `autodiscover_tasks`, beat schedule, `task_routes` | tasks called by name string (`send_task("x.y")`); retries and `acks_late` |
| Spring | `@RestController`/`@RequestMapping`, `@Scheduled`, `@KafkaListener`/`@RabbitListener`, `@EventListener`, `@Configuration` beans, `application.yml` profiles | AOP aspects (`@Transactional`, `@Cacheable`) wrap calls; the active profile picks beans |
| Express / NestJS | `app.use`/`router.METHOD`, Nest `@Controller` + module `imports`/`providers`, guards, interceptors, pipes | middleware order is registration order; Nest DI resolves providers by token |
| Rails | `config/routes.rb` (`resources` expands to 7 routes), `app/jobs`, `config/initializers`, callbacks in models | `before_action` filters, model callbacks, concerns |
| Go | `main` packages under `cmd/`, `http.HandleFunc`/router setup (chi, gin, echo), `cobra` command tree | `init()` functions register handlers or drivers on import |
| React / SPA | the router config (`createBrowserRouter`, file-based routes in `app/` or `pages/`), the root providers | data loaders and query hooks fire requests on mount; providers wrap every page |
| Kubernetes / compose | `command`/`args`/`CMD` per container, `CronJob.spec.schedule`, init containers, `Job`s run by Helm hooks or ArgoCD sync waves | one image started with different commands is several entry points |

## Grep starters

Adjust to the stack the manifest shows; every hit is a lead to open, not an entry point yet.

```bash
git grep -nE '@(app|router|bp)\.(get|post|put|patch|delete|route)\(|path\(|re_path\(|router\.register\(' -- '*.py'
git grep -nE '@(shared_task|app\.task|periodic_task)|beat_schedule|crontab\(' -- '*.py'
git grep -nE 'class Command\(BaseCommand\)|@click\.command|typer\.Typer\(|add_parser\(' -- '*.py'
git grep -nE '@receiver\(|\.connect\(|def ready\(' -- '*.py'
git grep -nE 'kind:\s*(CronJob|Job|Deployment|StatefulSet)' -- '*.yaml' '*.yml'
git grep -nE '\[project\.scripts\]|console_scripts|"bin":' -- pyproject.toml setup.cfg package.json
```
