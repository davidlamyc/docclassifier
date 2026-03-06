import { useState, useEffect } from "react";
import { Table, Tag, Card, Typography, Button, Modal, Descriptions, Space, message } from "antd";
import { EyeOutlined } from "@ant-design/icons";
import { getInferenceResults } from "../services/api";

const { Title, Text } = Typography;

export default function ResultsPage() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selected, setSelected] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const res = await getInferenceResults();
      setResults(res.data);
    } catch { message.error("Failed to load results"); }
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const columns = [
    { title: "Filename", dataIndex: "filename", key: "filename" },
    {
      title: "Classification",
      dataIndex: "predicted_classification",
      key: "classification",
      render: v => v ? <Tag color="green">{v}</Tag> : <Tag color="red">Unknown</Tag>
    },
    {
      title: "Extracted Fields",
      dataIndex: "extracted_fields",
      key: "fields",
      render: fields => fields ? (
        <Space wrap>
          {Object.keys(fields).slice(0, 3).map(k => <Tag key={k}>{k}</Tag>)}
          {Object.keys(fields).length > 3 && <Tag>+{Object.keys(fields).length - 3} more</Tag>}
        </Space>
      ) : null
    },
    { title: "Date", dataIndex: "created_at", key: "date", render: v => new Date(v).toLocaleString() },
    {
      title: "Actions", key: "actions",
      render: (_, r) => (
        <Button icon={<EyeOutlined />} size="small" onClick={() => setSelected(r)}>View</Button>
      )
    }
  ];

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0 }}>Inference Results</Title>
        <Button onClick={load}>Refresh</Button>
      </div>

      <Table
        dataSource={results}
        columns={columns}
        rowKey="id"
        loading={loading}
        pagination={{ pageSize: 15 }}
      />

      <Modal
        title={`Result: ${selected?.filename}`}
        open={!!selected}
        onCancel={() => setSelected(null)}
        footer={<Button onClick={() => setSelected(null)}>Close</Button>}
        width={680}
      >
        {selected && (
          <>
            <Descriptions bordered column={1} style={{ marginBottom: 16 }}>
              <Descriptions.Item label="Classification">
                <Tag color="green" style={{ fontSize: 14 }}>{selected.predicted_classification}</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="Reasoning">{selected.confidence_reasoning}</Descriptions.Item>
              <Descriptions.Item label="Classified At">{new Date(selected.created_at).toLocaleString()}</Descriptions.Item>
            </Descriptions>

            <Title level={5}>Extracted Fields</Title>
            <Descriptions bordered column={1}>
              {selected.extracted_fields && Object.entries(selected.extracted_fields).map(([k, v]) => (
                <Descriptions.Item key={k} label={k.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase())}>
                  {v ?? <Text type="secondary">Not found</Text>}
                </Descriptions.Item>
              ))}
            </Descriptions>
          </>
        )}
      </Modal>
    </div>
  );
}
