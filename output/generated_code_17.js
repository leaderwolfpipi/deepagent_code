// controllers/authController.js
const jwt = require('jsonwebtoken');
const { validationResult } = require('express-validator');
const User = require('../models/User');
const config = require('../config/config');
const logger = require('../utils/logger');

// 用户登录
exports.login = async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }
    
    const { username, password } = req.body;
    
    // 查找用户
    const user = await User.findOne({ username });
    
    if (!user) {
      return res.status(400).json({ message: '用户名或密码错误' });
    }
    
    // 验证密码
    const isMatch = await user.comparePassword(password);
    
    if (!isMatch) {
      return res.status(400).json({ message: '用户名或密码错误' });
    }
    
    if (!user.active) {
      return res.status(400).json({ message: '账号已被禁用，请联系管理员' });
    }
    
    // 生成JWT
    const payload = {
      id: user.id,
      username: user.username,
      role: user.role
    };
    
    const token = jwt.sign(payload, config.jwtSecret, { expiresIn: config.jwtExpiration });
    
    logger.info(`用户 ${username} 登录成功`);
    
    res.json({
      token,
      user: {
        id: user.id,
        username: user.username,
        email: user.email,
        role: user.role
      }
    });
  } catch (err) {
    logger.error(`登录错误: ${err.message}`);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 获取当前用户信息
exports.getProfile = async (req, res) => {
  try {
    const user = await User.findById(req.user.id).select('-password');
    res.json(user);
  } catch (err) {
    logger.error(`获取用户资料错误: ${err.message}`);
    res.status(500).json({ message: '服务器错误' });
  }
};