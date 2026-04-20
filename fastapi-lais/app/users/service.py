from typing import List
import bcrypt
from sqlmodel import select
from .schema import User, UserCreateModel, UserQueryModel, UserUpdateModel
from .exception import EmailAlreadyTaken, UserNotFound
from ..db.db_connection import DatabaseConnection


class UserService:

    async def get_all_users(self, user_data: UserQueryModel) -> List[User]:
        with DatabaseConnection.get_session() as session:
            # Start with a base query
            statement = select(User)

            # Build filters dynamically based on provided fields
            filters = []
            if user_data.email:
                filters.append(User.email == user_data.email)
            if user_data.name:
                filters.append(User.name == user_data.name)

            # Apply the filters using OR if either name or email is provided
            if filters:
                statement = statement.where(and_(*filters))

            # Execute the query
            users = session.exec(statement).all()

            return users

    async def get_user_by_email(self, email: str) -> User | None:
        with DatabaseConnection.get_session() as session:
            statement = select(User).where(User.email == email)
            user = session.exec(statement).first()
            if not user:
                return None
            return user

    async def get_user_by_id(self, user_id: str) -> User | None:
        with DatabaseConnection.get_session() as session:
            user = session.get(User, user_id)
            if not user:
                return None
            return user

    async def create_user(self, user_data: UserCreateModel) -> User:
        with DatabaseConnection.get_session() as session:
            statement = select(User).where(User.email == user_data.email)
            existing_user_ref = session.exec(statement).first()
            if existing_user_ref:
                raise EmailAlreadyTaken()

            user_data.password = bcrypt.hashpw(user_data.password, bcrypt.gensalt())

            new_user = User(
                email=user_data.email, name=user_data.name, password=user_data.password
            )

            session.add(new_user)
            session.commit()
            del new_user.password
            return new_user.get().to_dict()

    async def update_user(
        self, user_id: str, user_update_data: UserUpdateModel
    ) -> User:
        with DatabaseConnection.get_session() as session:
            statement = select(User).where(User.id == user_id)
            results = session.exec(statement)
            user = results.one()
            if not user:
                return None

            if user_update_data.name:
                user.name = user_update_data.name
            session.add(user)
            del user.password
            return user

    async def delete_user(self, user_id: str) -> dict | None:
        with DatabaseConnection.get_session() as session:
            statement = select(User).where(User.id == user_id)
            results = session.exec(statement)
            user = results.one()
            if not user:
                return None

            session.delete(user)

        return {}
