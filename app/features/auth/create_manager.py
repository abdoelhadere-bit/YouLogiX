from getpass import getpass

from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.features.auth.model import Role, User
from app.features.auth.repository import get_user_by_email
from app.features.auth.security import hash_password


def main() -> None:
    email = input("Email du gestionnaire : ").strip().lower()
    password = getpass("Mot de passe (8 caractères minimum) : ")
    confirmation = getpass("Confirmer le mot de passe : ")

    if len(password) < 8:
        raise SystemExit("Le mot de passe doit contenir au moins 8 caractères.")
    if password != confirmation:
        raise SystemExit("Les mots de passe ne correspondent pas.")

    with SessionLocal() as db:
        if get_user_by_email(db, email) is not None:
            raise SystemExit("Un compte utilise déjà cette adresse email.")

        user = User(
            email=email,
            password_hash=hash_password(password),
            role=Role.GESTIONNAIRE,
            is_active=True,
        )
        db.add(user)
        try:
            db.commit()
        except IntegrityError as error:
            db.rollback()
            raise SystemExit("Impossible de créer ce compte gestionnaire.") from error

    print(f"Compte gestionnaire créé : {email}")


if __name__ == "__main__":
    main()
