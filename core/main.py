from fastapi import FastAPI, Depends, Response, Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
from tasks.routes import router as tasks_routes
from users.routes import router as users_routes
from auth.jwt_auth import get_authenticated_user
from users.models import UserModel
import time
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

tags_metadata = [
    {
        "name": "tasks",
        "description": "Operations related to task management",
        "externalDocs": {
            "description": "More about tasks",
            "url": "http://example.com/docs/tasks"
        }
    }
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Application startup")
    yield
    print("Applicaton shutdown")

app = FastAPI(title="Todo Application",
              description="This is a Todo application with FastAPI",
              version="0.0.1",
              contact={"name": "Mahtab Babaei",
                       "url": "https://github.com/mahtab-babaei",
                       "email": "mahtaab.babaei@gmail.com"
                       },
              lifespan=lifespan,
              openapi_tags=tags_metadata
              )

app.include_router(tasks_routes)
app.include_router(users_routes)

# Enable Gzip to compress responses larger than 1000 bytes
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.get("/")
async def read_root():
    return {"message": "This response will be condensed if necessary."}


@app.get("/public")
def public_route():
    return {"message": "this is a public route"}


@app.get("/private")
def private_route(user: UserModel = Depends(get_authenticated_user)):
    print(user.username)
    return {"message": "this is a private route"}


@app.post("/set-cookie")
def set_cookie(response: Response):
    response.set_cookie(key="test", value="somthing")
    return {"message": "cookie hs been set successfuly"}


@app.get("/get-cookie")
def get_cookie(request: Request):
    print(request.cookies.get("test"))
    return {"message": "cookie hs been get successfuly"}


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

origins = [
    "http://localhost",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    error_response = {
        "error": True,
        "status_code": exc.status_code,
        "detail": str(exc.detail)
    }
    return JSONResponse(status_code=exc.status_code, content=error_response)


@app.exception_handler(RequestValidationError)
async def http_validation_exception_handler(request, exc):
    error_response = {
        "error": True,
        "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
        "detail": "There was a problem with your form request",
        "detail": exc.errors()
    }
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, content=error_response)
