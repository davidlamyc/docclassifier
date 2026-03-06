import { useState } from "react";
import { Upload, Button, Card, Typography, Spin, Alert, Result, Tag, Descriptions } from "antd";
import { InboxOutlined, SearchOutlined } from "@ant-design/icons";
import { classifyDocument } from "../services/api";

const { Title, Text } = Typography;
const { Dragger } = Upload;

export default function InferencePage() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleClassify = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await classifyDocument(file);
      setResult(res.data);
    } catch (e) {
      setError(e.response?.data?.detail || "Classification failed");
    }
    setLoading(false);
  };

  const reset = () => {
    setFile(null);
    setResult(null);
    setError(null);
  };

  return (
    <div>
      <Title level={4}>Classify a Document</Title>
      <Text type="secondary">Upload a PDF and the system will classify it and extract structured fields.</Text>

      {!result && (
        <Card style={{ marginTop: 20 }}>
          <Dragger
            accept=".pdf"
            maxCount={1}
            beforeUpload={(f) => { setFile(f); return false; }}
            onRemove={() => setFile(null)}
            fileList={file ? [{ uid: "1", name: file.name, status: "done" }] : []}
          >
            <p className="ant-upload-drag-icon"><InboxOutlined /></p>
            <p className="ant-upload-text">Click or drag a PDF here to classify</p>
          </Dragger>

          <Button
            type="primary"
            icon={<SearchOutlined />}
            disabled={!file}
            loading={loading}
            onClick={handleClassify}
            size="large"
            style={{ marginTop: 16, width: "100%" }}
          >
            Classify Document
          </Button>
        </Card>
      )}

      {loading && (
        <Card style={{ marginTop: 20, textAlign: "center" }}>
          <Spin size="large" tip="Analyzing document with GPT-4o..." />
          <p style={{ marginTop: 16, color: "#666" }}>Extracting text → Building embeddings → Retrieving examples → Classifying...</p>
        </Card>
      )}

      {error && (
        <Alert type="error" message={error} style={{ marginTop: 20 }} showIcon
          action={<Button onClick={reset}>Try Again</Button>}
        />
      )}

      {result && !loading && (
        <div style={{ marginTop: 20 }}>
          <Result
            status="success"
            title="Document Classified"
            subTitle={
              <div>
                <Tag color="green" style={{ fontSize: 16, padding: "4px 12px" }}>
                  {result.predicted_classification}
                </Tag>
              </div>
            }
          />

          <Card title="Classification Details" style={{ marginBottom: 16 }}>
            <Descriptions bordered column={1}>
              <Descriptions.Item label="Filename">{result.filename}</Descriptions.Item>
              <Descriptions.Item label="Classification">
                <Tag color="blue" style={{ fontSize: 14 }}>{result.predicted_classification}</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="Reasoning">{result.confidence_reasoning}</Descriptions.Item>
              <Descriptions.Item label="Classified At">{new Date(result.created_at).toLocaleString()}</Descriptions.Item>
            </Descriptions>
          </Card>

          <Card title="Extracted Fields">
            {result.extracted_fields && Object.keys(result.extracted_fields).length > 0 ? (
              <Descriptions bordered column={1}>
                {Object.entries(result.extracted_fields).map(([key, value]) => (
                  <Descriptions.Item key={key} label={key.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase())}>
                    {value ?? <Text type="secondary">Not found</Text>}
                  </Descriptions.Item>
                ))}
              </Descriptions>
            ) : (
              <Alert type="warning" message="No fields were extracted" />
            )}
          </Card>

          <Button style={{ marginTop: 16 }} onClick={reset}>Classify Another Document</Button>
        </div>
      )}
    </div>
  );
}
