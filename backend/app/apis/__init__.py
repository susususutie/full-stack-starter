from app.apis.data_center import view  # noqa: F401
from app.apis.data_center.serializer import ns as data_center_ns


def register_namespaces(api):
    api.add_namespace(data_center_ns)
