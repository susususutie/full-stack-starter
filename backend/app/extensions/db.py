from flask_sqlalchemy import SQLAlchemy

from app.common.exception.base import DatabaseCommitError


db = SQLAlchemy()


def db_commit(err_prefix="数据库提交失败"):
    try:
        db.session.commit()
    except Exception as exc:
        db.session.rollback()
        raise DatabaseCommitError(message=f"{err_prefix}: {exc}") from exc


def db_flush(err_prefix="数据库刷新失败"):
    try:
        db.session.flush()
    except Exception as exc:
        db.session.rollback()
        raise DatabaseCommitError(message=f"{err_prefix}: {exc}") from exc
