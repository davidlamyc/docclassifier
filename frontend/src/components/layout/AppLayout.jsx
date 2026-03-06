import { Layout, Menu } from "antd";
import { FileTextOutlined, UploadOutlined, SearchOutlined } from "@ant-design/icons";
import { useNavigate, useLocation } from "react-router-dom";

const { Header, Sider, Content } = Layout;

const menuItems = [
  { key: "/", icon: <FileTextOutlined />, label: "Classifications" },
  { key: "/training", icon: <UploadOutlined />, label: "Training" },
  { key: "/inference", icon: <SearchOutlined />, label: "Classify Document" },
  { key: "/results", icon: <FileTextOutlined />, label: "Results" },
];

export default function AppLayout({ children }) {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider width={220} theme="dark">
        <div style={{ padding: "20px 16px", color: "#fff", fontWeight: 700, fontSize: 16, borderBottom: "1px solid #333" }}>
          📄 DocClassifier
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header style={{ background: "#fff", padding: "0 24px", borderBottom: "1px solid #f0f0f0" }}>
          <h2 style={{ margin: 0, fontSize: 18 }}>Document Classification System</h2>
        </Header>
        <Content style={{ margin: 24, padding: 24, background: "#fff", borderRadius: 8, minHeight: 400 }}>
          {children}
        </Content>
      </Layout>
    </Layout>
  );
}
