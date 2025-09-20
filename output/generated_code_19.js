// controllers/toolController.js
const { validationResult } = require('express-validator');
const Tool = require('../models/Tool');
const logger = require('../utils/logger');

// 获取所有工具
exports.getTools = async (req, res) => {
  try {
    const { category, status } = req.query;
    let query = {};
    
    if (category) {
      query.category = category;
    }
    
    if (status) {
      query.status = status;
    }
    
    const tools = await Tool.find(query).populate('createdBy', 'username');
    res.json(tools);
  } catch (err) {
    logger.error(`获取工具列表错误: ${err.message}`);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 获取单个工具
exports.getToolById = async (req, res) => {
  try {
    const tool = await Tool.findById(req.params.id).populate('createdBy', 'username');
    
    if (!tool) {
      return res.status(404).json({ message: '工具不存在' });
    }
    
    res.json(tool);
  } catch (err) {
    logger.error(`获取工具详情错误: ${err.message}`);
    
    if (err.kind === 'ObjectId') {
      return res.status(404).json({ message: '工具不存在' });
    }
    
    res.status(500).json({ message: '服务器错误' });
  }
};

// 创建工具
exports.createTool = async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }
    
    const { name, description, version, category, path, icon, status } = req.body;
    
    // 检查工具名称是否已存在
    let tool = await Tool.findOne({ name });
    if (tool) {
      return res.status(400).json({ message: '工具名称已存在' });
    }
    
    // 创建新工具
    tool = new Tool({
      name,
      description,
      version,
      category,
      path,
      icon: icon || 'default-icon.png',
      status: status || 'active',
      createdBy: req.user.id
    });
    
    await tool.save();
    
    logger.info(`新工具创建成功: ${name}`);
    
    res.status(201).json(tool);
  } catch (err) {
    logger.error(`创建工具错误: ${err.message}`);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 更新工具
exports.updateTool = async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }
    
    const { name, description, version, category, path, icon, status } = req.body;
    
    // 查找工具
    let tool = await Tool.findById(req.params.id);
    
    if (!tool) {
      return res.status(404).json({ message: '工具不存在' });
    }
    
    // 检查工具名称是否已被其他工具使用
    if (name && name !== tool.name) {
      const existingTool = await Tool.findOne({ name });
      if (existingTool) {
        return res.status(400).json({ message: '工具名称已存在' });
      }
    }
    
    // 更新工具信息
    if (name) tool.name = name;
    if (description) tool.description = description;
    if (version) tool.version = version;
    if (category) tool.category = category;
    if (path) tool.path = path;
    if (icon) tool.icon = icon;
    if (status) tool.status = status;
    
    await tool.save();
    
    logger.info(`工具更新成功: ${tool.name}`);
    
    res.json(tool);
  } catch (err) {
    logger.error(`更新工具错误: ${err.message}`);
    
    if (err.kind === 'ObjectId') {
      return res.status(404).json({ message: '工具不存在' });
    }
    
    res.status(500).json({ message: '服务器错误' });
  }
};

// 删除工具
exports.deleteTool = async (req, res) => {
  try {
    const tool = await Tool.findById(req.params.id);
    
    if (!tool) {
      return res.status(404).json({ message: '工具不存在' });
    }
    
    await tool.remove();
    
    logger.info(`工具删除成功: ${tool.name}`);
    
    res.json({ message: '工具已删除' });
  } catch (err) {
    logger.error(`删除工具错误: ${err.message}`);
    
    if (err.kind === 'ObjectId') {
      return res.status(404).json({ message: '工具不存在' });
    }
    
    res.status(500).json({ message: '服务器错误' });
  }
};

// 获取工具分类
exports.getToolCategories = async (req, res) => {
  try {
    const categories = await Tool.distinct('category');
    res.json(categories);
  } catch (err) {
    logger.error(`获取工具分类错误: ${err.message}`);
    res.status(500).json({ message: '服务器错误' });
  }
};