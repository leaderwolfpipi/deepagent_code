# 创建项目目录
mkdir mcp-backend
cd mcp-backend

# 初始化 package.json
npm init -y

# 安装依赖
npm install express mongoose jsonwebtoken bcrypt cors helmet express-validator multer morgan dotenv

# 开发依赖
npm install nodemon --save-dev

# 项目目录结构
mcp-backend/
├── config/               # 配置文件
│   └── db.js             # 数据库配置
├── controllers/          # 控制器
├── middlewares/          # 中间件
├── models/               # 数据模型
├── routes/               # 路由
├── services/             # 服务层
├── utils/                # 工具函数
├── uploads/              # 上传文件目录
├── .env                  # 环境变量
├── app.js                # 应用入口
└── package.json          # 项目依赖