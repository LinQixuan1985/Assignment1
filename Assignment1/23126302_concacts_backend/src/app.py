# app.py
# 本文件是使用 Flask 框架构建的简单联系人管理 API 服务

from flask import Flask, request, jsonify          # Flask 核心模块：用于创建 Web 应用、处理请求与响应
from config import Config                        # 从 config.py 导入配置类
from models import db, Contact                   # 从 models.py 导入数据库实例和 Contact 模型
from flask_cors import CORS                      # 用于处理跨域资源共享（CORS）

# 创建 Flask 应用实例
app = Flask(__name__)

# 启用 CORS，允许所有来源跨域访问（开发阶段方便，生产环境应限制为特定域名）
CORS(app)

# 从 Config 类加载配置（如数据库 URI、调试模式等）
app.config.from_object(Config)

# 将 SQLAlchemy 数据库实例与 Flask 应用绑定
db.init_app(app)

# 在应用上下文中创建所有数据库表（如果表不存在）
# Flask-SQLAlchemy 需要在应用上下文中操作数据库
with app.app_context():
    db.create_all()  # 自动根据模型创建表结构（仅当表不存在时）

# 获取所有联系人（GET /api/contacts）
@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    # 查询数据库中所有 Contact 记录
    contacts = Contact.query.all()
    # 返回 JSON 响应：包含成功状态、提示信息和联系人列表（每个联系人转换为字典）
    return jsonify({
        'success': True,
        'message': '获取成功',
        'data': [c.to_dict() for c in contacts]  # 使用模型中的 to_dict 方法序列化
    })

# 根据 ID 获取单个联系人（GET /api/contacts/<id>）
@app.route('/api/contacts/<int:id>', methods=['GET'])
def get_contact(id):
    # 根据主键 ID 查询联系人，若不存在则自动返回 404 错误
    contact = Contact.query.get_or_404(id, description="联系人不存在")
    return jsonify({
        'success': True,
        'message': '获取成功',
        'data': contact.to_dict()
    })

# 创建新联系人（POST /api/contacts）
@app.route('/api/contacts', methods=['POST'])
def create_contact():
    # 从请求体中获取 JSON 数据
    data = request.get_json()

    # 简单校验：确保 name 和 phone_number 字段存在且非空
    if not data or not data.get('name') or not data.get('phone_number'):
        return jsonify({'success': False, 'message': '姓名和电话不能为空'}), 400

    # 检查电话号码是否已存在（保证唯一性）
    existing = Contact.query.filter_by(phone_number=data['phone_number']).first()
    if existing:
        return jsonify({'success': False, 'message': '电话号码已存在'}), 409  # 409 Conflict

    # 创建新的 Contact 实例，email 和 address 为可选字段（使用 .get() 避免 KeyError）
    contact = Contact(
        name=data['name'],
        phone_number=data['phone_number'],
        email=data.get('email'),        # 可为 None
        address=data.get('address')     # 可为 None
    )

    # 将新对象加入数据库会话并提交
    db.session.add(contact)
    db.session.commit()

    # 返回创建成功的响应，状态码 201 表示“已创建”
    return jsonify({
        'success': True,
        'message': '创建成功',
        'data': contact.to_dict()
    }), 201

# 更新联系人信息（PUT /api/contacts/<id>）
@app.route('/api/contacts/<int:id>', methods=['PUT'])
def update_contact(id):
    # 查找要更新的联系人，不存在则返回 404
    contact = Contact.query.get_or_404(id, description="联系人不存在")
    
    # 获取请求中的 JSON 数据
    data = request.get_json()

    # 若请求体为空，返回错误
    if not data:
        return jsonify({'success': False, 'message': '无数据'}), 400

    # 出于数据一致性考虑，禁止修改电话号码（避免与其他联系人冲突）
    if 'phone_number' in data and data['phone_number'] != contact.phone_number:
        return jsonify({'success': False, 'message': '电话号码不可修改'}), 400

    # 更新字段：仅当请求中提供了对应字段时才更新，否则保留原值
    contact.name = data.get('name', contact.name)
    contact.email = data.get('email', contact.email)
    contact.address = data.get('address', contact.address)

    # 提交更改到数据库
    db.session.commit()

    return jsonify({
        'success': True,
        'message': '更新成功',
        'data': contact.to_dict()
    })

# 删除联系人（DELETE /api/contacts/<id>）
@app.route('/api/contacts/<int:id>', methods=['DELETE'])
def delete_contact(id):
    # 查找要删除的联系人
    contact = Contact.query.get_or_404(id, description="联系人不存在")
    
    # 从数据库中删除该记录
    db.session.delete(contact)
    db.session.commit()  # 提交事务

    # 返回删除成功的响应
    return jsonify({'success': True, 'message': '删除成功'})

# 全局错误处理：捕获 404 Not Found 错误
@app.errorhandler(404)
def not_found(error):
    # 返回结构化错误信息，使用 error.description（由 get_or_404 设置）
    return jsonify({'success': False, 'message': str(error.description)}), 404

# 全局错误处理：捕获 500 Internal Server Error
@app.errorhandler(500)
def internal_error(error):
    # 发生异常时回滚数据库事务，防止数据不一致
    db.session.rollback()
    return jsonify({'success': False, 'message': '服务器错误'}), 500

# 应用启动入口（仅在直接运行此脚本时生效）
if __name__ == '__main__':
    # 启动 Flask 开发服务器：
    # - debug=True：启用调试模式（自动重载、错误页面等）
    # - host='127.0.0.1'：仅本地访问（如需局域网访问可设为 '0.0.0.0'）
    # - port=5000：监听端口
    app.run(debug=True, host='127.0.0.1', port=5000)