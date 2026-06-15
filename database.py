

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-61e36261bd9948c1abadfe0b14f121ab-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE1MzMxMTUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjYmE1LWZkMDEtNzE2Ny1iYTk0LWQ5MjhiZjZjNWI5ZiJdfSwicnciOnsibnMiOlsiMDE5ZWNiYTUtZmQwMS03MTY3LWJhOTQtZDkyOGJmNmM1YjlmIl19fSwicmlkIjoiYTk5ZTY2MzgtNjJkOS00YjkwLTgxY2MtYTQzN2UzODczOWRhIn0.f_SH-KKbkFmkDlf1Dnd3CW4rO_QoqgnFLR4KokFaM7PIvuZ5OxfIVGqE78IddMzf-bxnEc5h8xPqAbWH3M-nBQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

