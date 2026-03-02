from fastapi import FastAPI, Request, Depends, Form, status 
from fastapi.responses import HTMLResponse, RedirectResponse
from  fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

import models
import auth 
from database import engine, SessionLocal

#creat the database tables
models.Base.metadata.create_all(bind = engine)

app = FastAPI()

# Setup Templates and static files 

templates = Jinja2Templates(directory = "templates")
app.mount("/static", StaticFiles(directory = "static"), name = "static")

#dependency to get the DB session 

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class = HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request":request})

#1. show the registration page 
@app.get("/register", response_class = HTMLResponse)
async def register(request: Request):
    return templates.TemplateResponse("register.html", {"request":request})

#2. handle the registration form submission 
# @app.post("/register")
# async def register_user(email:str =Form(...), password:str = Form(...), db: Session = Depends(get_db)):
#     #check if user already exists
#     existing_user  = db.query(models.User).filter(models.User.email == email).first()
#     if existing_user:
#         return "User already exists"

#     #Hash the password using an auth.py tool
#     hashed_pwd  = auth.get_password_hash(password)
#     #create new user
#     new_user = models.User(email=email, hashed_password=hashed_pwd)
#     db.add(new_user)
#     db.commit()
#     db.refresh(new_user)
#     return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)

@app.post("/register")
async def register_user(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    try:
        hashed_pw = auth.get_password_hash(password)
        new_user = models.User(email=email, hashed_password=hashed_pw)
        db.add(new_user)
        db.commit()
        return RedirectResponse(url="/", status_code=302)
    except Exception as e:
        # This will show you the ACTUAL error in your terminal
        print(f"DATABASE ERROR: {e}") 
        return "Check your terminal for the error message."


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(
    email: str = Form(...), 
    password: str = Form(...), 
    db: Session = Depends(get_db)
):
    # 1. Find the user by email
    user = db.query(models.User).filter(models.User.email == email).first()
    
    # 2. Check if user exists AND password is correct
    if not user or not auth.verify_password(password, user.hashed_password):
        return "Invalid Email or Password" # We'll improve this with a better UI later

    # 3. For now, just redirect to the home page on success
    # In the next step, we will add "Cookies" to remember the user is logged in
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)

# @app.get("/dashboard", response_class=HTMLResponse)
# async def dashboard(request: Request):
#     return "<h1>Welcome to your Dashboard!</h1><p>This is where your tasks will live.</p>"
# 1. View Dashboard
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    # For now, we fetch ALL tasks (Later we will filter by user)
    tasks = db.query(models.Task).all()
    return templates.TemplateResponse("dashboard.html", {"request": request, "tasks": tasks})

# 2. Add a Task
@app.post("/add-task")
async def add_task(
    title: str = Form(...), 
    description: str = Form(None), 
    db: Session = Depends(get_db)
):
    new_task = models.Task(title=title, description=description)
    db.add(new_task)
    db.commit()
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)

# 3. Delete a Task
@app.get("/delete/{task_id}")
async def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task:
        db.delete(task)
        db.commit()
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)
# 4. Toggle Task Completion
@app.get("/complete/{task_id}")
async def complete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task:
        # Switch the boolean: True becomes False, False becomes True
        task.is_completed = not task.is_completed
        db.commit()
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)