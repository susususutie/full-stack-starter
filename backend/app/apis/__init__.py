from app.apis.data_center import view  # noqa: F401
from app.apis.data_center.serializer import ns as data_center_ns
from app.apis.auth import view as auth_view  # noqa: F401
from app.apis.auth.serializer import ns as auth_ns
from app.apis.user import view as user_view  # noqa: F401
from app.apis.user.serializer import ns as user_ns


def register_namespaces(api):
    api.add_namespace(data_center_ns)
    api.add_namespace(auth_ns)
    api.add_namespace(user_ns)
