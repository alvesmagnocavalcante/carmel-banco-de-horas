import os

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from .service import DEMO_PASSWORD, MockHoursService

app = FastAPI(title="Carmel – Meu Banco de Horas", docs_url=None, redoc_url=None)
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SESSION_SECRET", "carmel-demo-local-change-me"), same_site="lax", https_only=False)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
service = MockHoursService()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    employee_id = request.session.get("employee_id")
    if employee_id and service.get_employee(employee_id):
        return RedirectResponse("/painel", status_code=303)
    return templates.TemplateResponse(request, "login.html", {"profiles": service.profiles(), "demo_password": DEMO_PASSWORD})


@app.post("/entrar")
def enter(request: Request, username: str = Form(...), password: str = Form(...)):
    person = service.authenticate(username, password)
    if person is None:
        return templates.TemplateResponse(
            request,
            "login.html",
            {"profiles": service.profiles(), "demo_password": DEMO_PASSWORD, "error": "Usuário ou senha demonstrativa inválidos.", "username": username},
            status_code=401,
        )
    request.session["employee_id"] = person["id"]
    return RedirectResponse("/painel", status_code=303)


@app.post("/sair")
def exit_demo(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)


def active_dashboard(request: Request, period: str):
    employee_id = request.session.get("employee_id")
    if not employee_id:
        return None
    return service.dashboard(employee_id, period)


@app.get("/painel", response_class=HTMLResponse)
def dashboard(request: Request, periodo: str = "all"):
    data = active_dashboard(request, periodo)
    if data is None:
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(request, "dashboard.html", data)


@app.get("/painel/conteudo", response_class=HTMLResponse)
def dashboard_content(request: Request, periodo: str = "all"):
    data = active_dashboard(request, periodo)
    if data is None:
        return HTMLResponse("Sessão encerrada. Atualize a página para selecionar um perfil.", status_code=401)
    return templates.TemplateResponse(request, "partials/dashboard_content.html", data)


@app.post("/painel/sincronizar", response_class=HTMLResponse)
def sync_dashboard(request: Request, periodo: str = Form("all")):
    data = active_dashboard(request, periodo)
    if data is None:
        return HTMLResponse("Sessão encerrada. Atualize a página para selecionar um perfil.", status_code=401)
    data["synced"] = True
    return templates.TemplateResponse(request, "partials/dashboard_content.html", data)
