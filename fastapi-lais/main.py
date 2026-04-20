from fastapi import FastAPI


from app.auth import controller as auth_controller
from app.users import controller as users_controller
from app.db.db_connection import DatabaseConnection


app = FastAPI()
app.include_router(auth_controller.router)
app.include_router(users_controller.router)


@app.get("/")
def read_root():
    return {"Hello": "World"}
