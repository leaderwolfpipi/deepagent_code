import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Layout, Menu, Typography, Alert } from 'antd';
import { CodeOutlined, HistoryOutlined, UserOutlined } from '@ant-design/icons';

import CodeEditor from './components/CodeEditor';
import ReviewDashboard from './pages/ReviewDashboard';
import LoginPage from './pages/LoginPage';

import './App.css';

const { Header, Content, Sider } = Layout;
const { Title } = Typography;

function App() {
  const [currentModel, setCurrentModel] = React.useState<string>('');

  React.useEffect(() => {
    // 获取当前使用的模型
    fetch('/api/')
      .then(res => res.json())
      .then(data => {
        setCurrentModel(data.current_model);
      })
      .catch(err => console.error('获取模型信息失败:', err));
  }, []);

  return (
    <div className="App">
      <Router>
        <Layout style={{ minHeight: '100vh' }}>
          <Header style={{ display: 'flex', alignItems: 'center' }}>
            <div style={{ color: 'white', fontSize: '18px', fontWeight: 'bold' }}>
              <CodeOutlined style={{ marginRight: 8 }} />
              智能代码审查系统
            </div>
            {currentModel && (
              <div style={{ marginLeft: 'auto', color: 'white' }}>
                当前模型: {currentModel}
              </div>
            )}
          </Header>
          
          <Layout>
            <Sider width={200} theme="light">
              <Menu
                mode="inline"
                defaultSelectedKeys={['1']}
                style={{ height: '100%', borderRight: 0 }}
                items={[
                  {
                    key: '1',
                    icon: <CodeOutlined />,
                    label: '代码分析'
                  },
                  {
                    key: '2', 
                    icon: <HistoryOutlined />,
                    label: '审查历史'
                  },
                  {
                    key: '3',
                    icon: <UserOutlined />,
                    label: '用户中心'
                  }
                ]}
              />
            </Sider>
            
            <Layout style={{ padding: '24px' }}>
              <Content>
                {currentModel !== '未设置' ? (
                  <Routes>
                    <Route path="/" element={<CodeEditor />} />
                    <Route path="/dashboard" element={<ReviewDashboard />} />
                    <Route path="/login" element={<LoginPage />} />
                  </Routes>
                ) : (
                  <Alert
                    message="模型未配置"
                    description="请设置 MODEL_NAME 环境变量来指定要使用的AI模型"
                    type="warning"
                    showIcon
                    style={{ marginBottom: 16 }}
                  />
                )}
              </Content>
            </Layout>
          </Layout>
        </Layout>
      </Router>
    </div>
  );
}

export default App;