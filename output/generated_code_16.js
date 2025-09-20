// middlewares/errorHandler.js
const logger = require('../utils/logger');

const errorHandler = (err, req, res, next) => {
  logger.error(`Error: ${err.message}`, { stack: err.stack });
  
  // MongoDB 错误处理
  if (err.name === 'ValidationError') {
    return res.status(400).json({
      message: '验证错误',
      errors: Object.values(err.errors).map(e => e.message)
    });
  }
  
  if (err.name === 'MongoError' && err.code === 11000) {
    return res.status(400).json({
      message: '数据已存在',
      error: err.message
    });
  }
  
  // JWT 错误处理
  if (err.name === 'JsonWebTokenError') {
    return res.status(401).json({ message: '无效的token' });
  }
  
  if (err.name === 'TokenExpiredError') {
    return res.status(401).json({ message: 'token已过期' });
  }
  
  // 默认错误处理
  const statusCode = err.statusCode || 500;
  const message = err.message || '服务器内部错误';
  
  res.status(statusCode).json({
    message,
    stack: process.env.NODE_ENV === 'production' ? '🥞' : err.stack
  });
};

module.exports = errorHandler;