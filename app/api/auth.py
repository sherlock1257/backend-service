from flask_restx import Namespace, Resource, fields
from flask import request
from app.extensions import db
from app.models import User
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token
)
from flask_jwt_extended import jwt_required, get_jwt_identity

from flask_jwt_extended import get_jwt


auth_ns = Namespace("auth", description="Authentication operations")

# مدل ثبت‌نام
register_model = auth_ns.model("RegisterModel", {
    "email": fields.String(required=True, description="User Email"),
    "name": fields.String(required=True, description="User Name"),
    "password": fields.String(required=True, description="User Password")
})

# مدل لاگین
login_model = auth_ns.model("LoginModel", {
    "email": fields.String(required=True),
    "password": fields.String(required=True)
})

# مدل پاسخ استاندارد
response_model = auth_ns.model("ResponseModel", {
    "success": fields.Boolean,
    "message": fields.String,
    "data": fields.Raw
})


@auth_ns.route("/register")
class Register(Resource):

    @auth_ns.expect(register_model)
    @auth_ns.marshal_with(response_model)
    def post(self):
        data = request.json

        if User.query.filter_by(email=data["email"]).first():
            return {
                "success": False,
                "message": "این ایمیل قبلاً ثبت شده است",
                "data": None
            }, 400

        user = User(
            email=data["email"],
            name=data["name"]
        )
        user.set_password(data["password"])

        db.session.add(user)
        db.session.commit()

        return {
            "success": True,
            "message": "ثبت نام با موفقیت انجام شد",
            "data": {
                "email": user.email,
                "name": user.name
            }
        }, 201


@auth_ns.route("/login")
class Login(Resource):

    @auth_ns.expect(login_model)
    @auth_ns.marshal_with(response_model)
    def post(self):
        data = request.json

        user = User.query.filter_by(email=data["email"]).first()

        if not user or not user.check_password(data["password"]):
            return {
                "success": False,
                "message": "ایمیل یا رمز عبور اشتباه است",
                "data": None
            }, 401

        # JWT subject باید string باشه
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        return {
            "success": True,
            "message": "ورود با موفقیت انجام شد",
            "data": {
                "access_token": access_token
            }
        }, 200
    
   
@auth_ns.route("/refresh")
class Refresh(Resource):

    @jwt_required(refresh=True)
    @auth_ns.marshal_with(response_model)
    def post(self):
        current_user = get_jwt_identity()

        new_access_token = create_access_token(identity=current_user)

        return {
            "success": True,
            "message": "توکن جدید ساخته شد",
            "data": {
                "access_token": new_access_token
            }
        }, 200
    


@auth_ns.route("/logout")
class Logout(Resource):

    @jwt_required()
    @auth_ns.marshal_with(response_model)
    def post(self):
        jti = get_jwt()["jti"]

        from app.models.token_blocklist import TokenBlocklist

        blocked_token = TokenBlocklist(jti=jti)
        db.session.add(blocked_token)
        db.session.commit()

        return {
            "success": True,
            "message": "با موفقیت خارج شدید",
            "data": None
        }, 200