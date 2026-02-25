from flask_restx import Api
from .auth import auth_ns
from .task import task_ns

authorizations = {
    "Bearer": {
        "type": "apiKey",
        "in": "header",
        "name": "Authorization"
    }
}

api = Api(
    title="Task Manager API",
    version="1.0",
    description="Professional Task Manager with JWT Authentication",
    authorizations=authorizations,
    security="Bearer",   # 👈 این خط خیلی مهمه
    mask=False
)

api.add_namespace(auth_ns)
api.add_namespace(task_ns)