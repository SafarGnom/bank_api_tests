from sqlalchemy.orm import Session
from src.main.api.db.models.credit_table import Credit


class CreditCrudDb:

    @staticmethod
    def get_credit_id(db: Session, credit_id: int) -> Credit | None:
        return (
            db.query(Credit)
            .filter(Credit.id == credit_id)
            .first()
        )

    @staticmethod
    def delete_credit(db: Session, credit_id: int) -> None:
        credit = db.get(Credit, credit_id)
        if credit:
            db.delete(credit)
            db.commit()

    @staticmethod
    def delete_credits_by_account_id(db: Session, account_id: int) -> None:
        db.query(Credit).filter(
            Credit.account_id == account_id
        ).delete(synchronize_session=False)

        db.commit()

    @staticmethod
    def get_credits_by_account_id(db: Session, account_id: int) -> list[Credit]:
        return db.query(Credit).filter(
            Credit.account_id == account_id
        ).all()


