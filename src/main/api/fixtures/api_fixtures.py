import pytest
from src.main.api.db.models.user_table import User
from src.main.api.models.create_credit_response import CreateCreditResponse
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.db.engine import SessionLocal
from src.main.api.db.crud.account_crud import AccountCrudDb
from src.main.api.db.crud.credit_crud import CreditCrudDb
from src.main.api.db.crud.transaction_crud import TransactionCrudDb
from src.main.api.models.create_account_response import CreateAccountResponse


@pytest.fixture
def api_manager(created_obj):
    manager = ApiManager(created_obj)

    yield manager

    print(f"Объекты для удаления: {created_obj}")

    db = SessionLocal()

    try:
        accounts = [
            obj for obj in created_obj
            if isinstance(obj, CreateAccountResponse)
        ]

        for account in reversed(accounts):
            print(f"Очищаем счет id={account.id}")

            # Получаем кредиты, связанные со счетом
            credits = CreditCrudDb.get_credits_by_account_id(
                db, account.id
            )

            # Удаляем транзакции по счету
            TransactionCrudDb.delete_transactions_by_account_id(
                db, account.id
            )

            # Удаляем транзакции по каждому кредиту
            for credit in credits:
                TransactionCrudDb.delete_transactions_by_credit_id(
                    db, credit.id
                )

            # Удаляем кредиты
            CreditCrudDb.delete_credits_by_account_id(
                db, account.id
            )

            # Удаляем счет
            AccountCrudDb.delete_account(db, account.id)


        users = [
            obj for obj in created_obj
            if isinstance(obj, CreateUserResponse)
        ]

        for user in reversed(users):
            print(f"Удаляем пользователя id={user.id}")
            manager.admin_steps.delete_user(user.id)

    finally:
        db.close()