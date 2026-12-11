from sqlalchemy import func, select

from northline.access import issue_token
from northline.models import Certificate, Job, Staff
from northline.seed import load_demo


def test_loading_the_demo_twice_preserves_records_and_staff_tokens(db):
    assert load_demo(db)
    db.commit()
    jobs = db.scalar(select(func.count()).select_from(Job))
    issued = db.scalar(select(func.count()).select_from(Certificate))
    assert jobs > issued > 0
    desk = db.scalar(select(Staff).where(Staff.login == "desk"))
    issue_token(desk)
    digest = desk.token_digest
    assert not load_demo(db)
    db.commit()
    assert db.scalar(select(func.count()).select_from(Job)) == jobs
    assert db.scalar(select(func.count()).select_from(Certificate)) == issued
    assert db.get(Staff, desk.id).token_digest == digest
