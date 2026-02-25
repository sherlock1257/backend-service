from flask_restx import Namespace, Resource, fields
from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import Task

task_ns = Namespace("tasks", description="Task operations")

task_model = task_ns.model("TaskModel", {
    "title": fields.String(required=True, description="Task Title"),
    "description": fields.String(description="Task Description")
})

update_task_model = task_ns.model("UpdateTaskModel", {
    "title": fields.String(description="Task Title"),
    "description": fields.String(description="Task Description")
})

response_model = task_ns.model("ResponseModel", {
    "success": fields.Boolean,
    "message": fields.String,
    "data": fields.Raw
})


# =============================
# LIST + CREATE
# =============================
@task_ns.route("/")
class TaskList(Resource):

    @jwt_required()
    @task_ns.expect(task_model)
    @task_ns.marshal_with(response_model)
    def post(self):
        current_user_id = int(get_jwt_identity())
        data = request.json

        task = Task(
            title=data["title"],
            description=data.get("description"),
            user_id=current_user_id
        )

        db.session.add(task)
        db.session.commit()

        return {
            "success": True,
            "message": "تسک با موفقیت اضافه شد",
            "data": {"id": task.id}
        }, 201


    @jwt_required()
    @task_ns.marshal_with(response_model)
    def get(self):
        current_user_id = int(get_jwt_identity())

        completed_filter = request.args.get("completed")

        query = Task.query.filter_by(user_id=current_user_id)

        if completed_filter is not None:
            if completed_filter.lower() == "true":
                query = query.filter_by(completed=True)
            elif completed_filter.lower() == "false":
                query = query.filter_by(completed=False)

        tasks = query.all()

        return {
            "success": True,
            "message": "لیست تسک‌ها دریافت شد",
            "data": [
                {
                    "id": t.id,
                    "title": t.title,
                    "description": t.description,
                    "completed": t.completed
                }
                for t in tasks
            ]
        }, 200


# =============================
# UPDATE + DELETE
# =============================
@task_ns.route("/<int:task_id>")
class TaskDetail(Resource):

    @jwt_required()
    @task_ns.expect(update_task_model)
    @task_ns.marshal_with(response_model)
    def put(self, task_id):
        current_user_id = int(get_jwt_identity())

        task = Task.query.filter_by(id=task_id, user_id=current_user_id).first()

        if not task:
            return {
                "success": False,
                "message": "تسک یافت نشد",
                "data": None
            }, 404

        data = request.json

        if "title" in data:
            task.title = data["title"]

        if "description" in data:
            task.description = data["description"]

        db.session.commit()

        return {
            "success": True,
            "message": "تسک با موفقیت بروزرسانی شد",
            "data": {"id": task.id}
        }, 200


    @jwt_required()
    @task_ns.marshal_with(response_model)
    def delete(self, task_id):
        current_user_id = int(get_jwt_identity())

        task = Task.query.filter_by(id=task_id, user_id=current_user_id).first()

        if not task:
            return {
                "success": False,
                "message": "تسک یافت نشد",
                "data": None
            }, 404

        db.session.delete(task)
        db.session.commit()

        return {
            "success": True,
            "message": "تسک با موفقیت حذف شد",
            "data": None
        }, 200


# =============================
# TOGGLE COMPLETED
# =============================
@task_ns.route("/<int:task_id>/complete")
class TaskComplete(Resource):

    @jwt_required()
    @task_ns.marshal_with(response_model)
    def patch(self, task_id):
        current_user_id = int(get_jwt_identity())

        task = Task.query.filter_by(id=task_id, user_id=current_user_id).first()

        if not task:
            return {
                "success": False,
                "message": "تسک یافت نشد",
                "data": None
            }, 404

        task.completed = not task.completed
        db.session.commit()

        return {
            "success": True,
            "message": "وضعیت تسک تغییر کرد",
            "data": {
                "id": task.id,
                "completed": task.completed
            }
        }, 200