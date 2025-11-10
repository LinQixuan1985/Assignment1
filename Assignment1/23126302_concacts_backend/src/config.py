# config.py
import os

class Config:
    # MySQL 数据库连接
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:MySQL80@localhost/contacts_db'
    # 替换 your_password 为你的 MySQL 密码
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'your-secret-key'  # 用于 session，随便写一串字符