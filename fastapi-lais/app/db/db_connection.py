from sqlmodel import SQLModel, Session, create_engine


class DatabaseConnection:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance.engine = create_engine("sqlite:///database.db")
            SQLModel.metadata.create_all(cls._instance.engine)
        return cls._instance

    def get_session(self):
        with Session(self.engine) as session:
            yield session
