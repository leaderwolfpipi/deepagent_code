// controllers/userController.js
const { validationResult } = require('express-validator');
const User = require('../models/User');
const logger = require('../utils/logger');

// 获取所有用户
exports.getUsers = async (req, res) => {
  try {
    const users = await User.find().select('-password');
    res.json(users);
  } catch (err) {
    logger.error(`获取用户列表错误: ${err.message}`);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 获取单个用户
exports.getUserById = async (req, res) => {
  try {
    const user = await User.findById(req.params.id).select('-password');
    
    if (!user) {
      return res.status(404).json({ message: '用户不存在' });
    }
    
    res.json(user);
  } catch (err) {
    logger.error(`获取用户详情错误: ${err.message}`);
    
    if (err.kind === 'ObjectId') {
      return res.status(404).json({ message: '用户不存在' });
    }
    
    res.status(500).json({ message: '服务器错误' });
  }
};

// 创建用户
exports.createUser = async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }
    
    const { username, email, password, role } = req.body;
    
    // 检查用户名是否已存在
    let user = await User.findOne({ username });
    if (user) {
      return res.status(400).json({ message: '用户名已存在' });
    }
    
    // 检查邮箱是否已存在
    user = await User.findOne({ email });
    if (user) {
      return res.status(400).json({ message: '邮箱已存在' });
    }
    
    // 创建新用户
    user = new User({
      username,
      email,
      password,
      role: role || 'user'
    });
    
    await user.save();
    
    logger.info(`新用户创建成功: ${username}`);
    
    res.status(201).json({
      id: user.id,
      username: user.username,
      email: user.email,
      role: user.role
    });
  } catch (err) {
    logger.error(`创建用户错误: ${err.message}`);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 更新用户
exports.updateUser = async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }
    
    const { username, email, role, active } = req.body;
    
    // 查找用户
    let user = await User.findById(req.params.id);
    
    if (!user) {
      return res.status(404).json({ message: '用户不存在' });
    }
    
    // 检查用户名是否已被其他用户使用
    if (username && username !== user.username) {
      const existingUser = await User.findOne({ username });
      if (existingUser) {
        return res.status(400).json({ message: '用户名已存在' });
      }
    }
    
    // 检查邮箱是否已被其他用户使用
    if (email && email !== user.email) {
      const existingUser = await User.findOne({ email });
      if (existingUser) {
        return res.status(400).json({ message: '邮箱已存在' });
      }
    }
    
    // 更新用户信息
    if (username) user.username = username;
    if (email) user.email = email;
    if (role) user.role = role;
    if (active !== undefined) user.active = active;
    
    await user.save();
    
    logger.info(`用户更新成功: ${user.username}`);
    
    res.json({
      id: user.id,
      username: user.username,
      email: user.email,
      role: user.role,
      active: user.active
    });
  } catch (err) {
    logger.error(`更新用户错误: ${err.message}`);
    
    if (err.kind === 'ObjectId') {
      return res.status(404).json({ message: '用户不存在' });
    }
    
    res.status(500).json({ message: '服务器错误' });
  }
};

// 删除用户
exports.deleteUser = async (req, res) => {
  try {
    const user = await User.findById(req.params.id);
    
    if (!user) {
      return res.status(404).json({ message: '用户不存在' });
    }
    
    await user.remove();
    
    logger.info(`用户删除成功: ${user.username}`);
    
    res.json({ message: '用户已删除' });
  } catch (err) {
    logger.error(`删除用户错误: ${err.message}`);
    
    if (err.kind === 'ObjectId') {
      return res.status(404).json({ message: '用户不存在' });
    }
    
    res.status(500).json({ message: '服务器错误' });
  }
};