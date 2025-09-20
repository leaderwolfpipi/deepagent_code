import React, { useState } from 'react';
import { Card, Input, Button, Select, Upload, message, Spin, Typography, Divider } from 'antd';
import { UploadOutlined, PlayCircleOutlined } from '@ant-design/icons';
import type { UploadProps } from 'antd';

const { TextArea } = Input;
const { Option } = Select;
const { Title, Text } = Typography;

interface AnalysisResult {
  review_id: string;
  status: string;
  issues: Array<{
    type: string;
    line?: number;
    message: string;
    severity: string;
  }>;
  metrics: {
    lines_of_code: number;
    functions?: number;
    classes?: number;
    complexity?: number;
  };
  suggestions: string[];
  score: number;
}

const CodeEditor: React.FC = () => {
  const [code, setCode] = useState<string>('');
  const [language, setLanguage] = useState<string>('python');
  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  const handleAnalyze = async () => {
    if (!code.trim()) {
      message.warning('请输入要分析的代码');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('/api/reviews/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token') || 'demo-token'}`
        },
        body: JSON.stringify({
          code,
          language,
          rules: []
        })
      });

      if (response.ok) {
        const data = await response.json();
        setResult(data);
        message.success('代码分析完成');
      } else {
        message.error('分析失败，请检查代码或网络连接');
      }
    } catch (error) {
      message.error('分析请求失败');
      console.error('Analysis error:', error);
    } finally {
      setLoading(false);
    }
  };

  const uploadProps: UploadProps = {
    name: 'file',
    action: '/api/reviews/upload',
    headers: {
      authorization: `Bearer ${localStorage.getItem('token') || 'demo-token'}`,
    },
    onChange(info) {
      if (info.file.status === 'done') {
        message.success(`${info.file.name} 文件上传成功`);
        if (info.file.response) {
          setResult(info.file.response.review);
        }
      } else if (info.file.status === 'error') {
        message.error(`${info.file.name} 文件上传失败`);
      }
    },
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'error': return '#ff4d4f';
      case 'warning': return '#faad14';
      case 'info': return '#1890ff';
      default: return '#666';
    }
  };

  return (
    <div style={{ padding: '20px' }}>
      <Title level={2}>代码智能分析</Title>
      
      <Card title="代码输入" style={{ marginBottom: 16 }}>
        <div style={{ marginBottom: 16 }}>
          <Text strong>编程语言：</Text>
          <Select 
            value={language} 
            onChange={setLanguage}
            style={{ width: 120, marginLeft: 8, marginRight: 16 }}
          >
            <Option value="python">Python</Option>
            <Option value="javascript">JavaScript</Option>
            <Option value="typescript">TypeScript</Option>
            <Option value="java">Java</Option>
            <Option value="cpp">C++</Option>
          </Select>
          
          <Upload {...uploadProps}>
            <Button icon={<UploadOutlined />}>上传文件</Button>
          </Upload>
        </div>
        
        <TextArea
          placeholder="请输入要分析的代码..."
          value={code}
          onChange={(e) => setCode(e.target.value)}
          rows={12}
          style={{ fontFamily: 'monospace', fontSize: '14px' }}
        />
        
        <div style={{ marginTop: 16, textAlign: 'right' }}>
          <Button 
            type="primary" 
            icon={<PlayCircleOutlined />}
            onClick={handleAnalyze}
            loading={loading}
            size="large"
          >
            开始分析
          </Button>
        </div>
      </Card>

      {result && (
        <Card title="分析结果">
          <div style={{ marginBottom: 16 }}>
            <Title level={4}>
              代码质量评分: 
              <span style={{ 
                color: result.score >= 80 ? '#52c41a' : result.score >= 60 ? '#faad14' : '#ff4d4f',
                marginLeft: 8
              }}>
                {result.score}/100
              </span>
            </Title>
          </div>

          <Divider />

          <div style={{ marginBottom: 16 }}>
            <Title level={5}>代码指标</Title>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '16px' }}>
              <div>总行数: {result.metrics.lines_of_code}</div>
              {result.metrics.functions && <div>函数数: {result.metrics.functions}</div>}
              {result.metrics.classes && <div>类数: {result.metrics.classes}</div>}
              {result.metrics.complexity && <div>复杂度: {result.metrics.complexity}</div>}
            </div>
          </div>

          {result.issues.length > 0 && (
            <>
              <Divider />
              <div style={{ marginBottom: 16 }}>
                <Title level={5}>发现的问题 ({result.issues.length})</Title>
                {result.issues.map((issue, index) => (
                  <div key={index} style={{ 
                    padding: '8px 12px', 
                    border: '1px solid #d9d9d9', 
                    borderRadius: '4px',
                    marginBottom: '8px',
                    borderLeftColor: getSeverityColor(issue.severity),
                    borderLeftWidth: '4px'
                  }}>
                    <div style={{ fontWeight: 'bold', color: getSeverityColor(issue.severity) }}>
                      {issue.type.toUpperCase()} {issue.line && `(行 ${issue.line})`}
                    </div>
                    <div>{issue.message}</div>
                  </div>
                ))}
              </div>
            </>
          )}

          {result.suggestions.length > 0 && (
            <>
              <Divider />
              <div>
                <Title level={5}>改进建议</Title>
                <ul>
                  {result.suggestions.map((suggestion, index) => (
                    <li key={index}>{suggestion}</li>
                  ))}
                </ul>
              </div>
            </>
          )}
        </Card>
      )}
    </div>
  );
};

export default CodeEditor;