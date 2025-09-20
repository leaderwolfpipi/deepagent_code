// middlewares/auth.js
const jwt = require('jsonwebtoken');
const config = require('../config/config');
const User = require('../models/User');
const logger = require('../utils/logger');

exports.authenticate = async (req, res, next) => {
  try {
    // 获取请求头中的token
    const token = req.header('Authorization')?.replace('Bearer ', '');
    
    if (!token) {
      return res.status(401).json({ message: '未授权，请登录' });
    }
    
    // 验证token
    const decoded = jwt.verify(token, config.jwtSecret);
    
    // 查找用户
    const user = await User.findById(decoded.id);
    
    if (!user || !user.active) {
      return res.status(401).json({ message: '用户不存在或已被禁用' });
    }
    
    // 将用户信息添加到请求对象
    req.user = user;
    next();
  } catch (err) {
    logger.error(`认证错误: ${err.message}`);
    return res.status(401).json({ message: '认证失败，请重新登录' });
  }
};

exports.authorize = (roles = []) => {
  return (req, res, next) => {
    if (!req.user) {
      return res.status(401).json({ message: '未授权，请登录' });
    }
    
    if (roles.length && !roles.includes(req.user.role)) {
      return res.status(403).json({ message: '没有权限执行此操作' });
    }
    
    next();
  };
};