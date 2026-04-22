import React from 'react';
import ReactDOM from 'react-dom/client';
import { ConfigProvider, App as AntdApp } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import App from './App.jsx';
import './styles/app.less';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#157f72',
          colorInfo: '#157f72',
          colorSuccess: '#2f855a',
          colorWarning: '#d97706',
          colorError: '#d64545',
          borderRadius: 6,
          fontFamily:
            '"Avenir Next", "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif'
        },
        components: {
          Button: {
            controlHeight: 36,
            borderRadius: 6
          },
          Card: {
            borderRadiusLG: 8
          },
          Table: {
            headerBg: '#f2f6f5',
            headerColor: '#18312e'
          }
        }
      }}
    >
      <AntdApp>
        <App />
      </AntdApp>
    </ConfigProvider>
  </React.StrictMode>
);
