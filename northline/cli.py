import argparse

from sqlalchemy import select
from sqlalchemy.orm import Session

from northline.access import issue_token
from northline.config import engine
from northline.models import Staff
from northline.seed import load_demo


def main():
    parser = argparse.ArgumentParser(prog="python -m northline.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("seed", help="Load the local workshop records.")
    token = commands.add_parser("token", help="Issue a new bearer token for one staff member.")
    token.add_argument("login")
    args = parser.parse_args()
    with Session(engine()) as db, db.begin():
        if args.command == "seed":
            result = "Demo records loaded." if load_demo(db) else "Demo records already present."
        else:
            person = db.scalar(select(Staff).where(Staff.login == args.login).with_for_update())
            if person is None:
                parser.exit(1, f"Unknown staff login: {args.login}\n")
            result = issue_token(person)
    print(result)


if __name__ == "__main__":
    main()
