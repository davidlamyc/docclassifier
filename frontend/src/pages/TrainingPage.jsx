import { useState, useEffect } from "react";
import {
  Select, Upload, Button, Table, Tag, message, Card,
  Space, Popconfirm, Typography, Alert, Steps
} from "antd";
import { UploadOutlined, InboxOutlined, DeleteOutlined } from "@ant-design/icons";
import { getClassifications, ingestDocuments, getTrainingDocuments, deleteTrainingDocument } from "../services/api";

const { Title, Text } = Typography;
const { Dragger } = Upload;

export default function TrainingPage() {
  const [classifications, setClassifications] = useState([]);
  const [selectedClassification, setSelectedClassification] = useState(null);
  const [fileList, setFileList] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [documents, setDocuments] = useState([]);
  const [loadingDocs, setLoadingDocs] = useState(false);

  useEffect(() => {
    getClassifications().then(r => setClassifications(r.data)).catch(() => {});
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    setLoadingDocs(true);
    try {
      const res = await getTrainingDocuments();
      setDocuments(res.data);
    } catch { message.error("Failed to load documents"); }
    setLoadingDocs(false);
  };

  const handleIngest = async () => {
    if (!selectedClassification) return message.warning("Please select a classification");
    if (fileList.length === 0) return message.warning("Please select at least one PDF");

    setUploading(true);
    try {
      const files = fileList.map(f => f.originFileObj);
      await ingestDocuments(selectedClassification, files);
      message.success(`${fileList.length} document(s) ingested successfully`);
      setFileList([]);
      loadDocuments();
    } catch (e) {
      message.error(e.response?.data?.detail || "Ingestion failed");
    }
    setUploading(false);
  };

  const handleDelete = async (id) => {
    try {
      await deleteTrainingDocument(id);
      message.success("Deleted");
      loadDocuments();
    } catch { message.error("Delete failed"); }
  };

  const clsOptions = classifications.map(c => ({ value: c.id, label: c.name }));

  const columns = [
    { title: "Filename", dataIndex: "filename", key: "filename" },
    {
      title: "Classification",
      key: "classification_id",
      render: (_, r) => {
        const cls = classifications.find(c => c.id === r.classification_id);
        return cls ? <Tag color="blue">{cls.name}</Tag> : <Tag>Unknown</Tag>;
      }
    },
    { title: "Added", dataIndex: "created_at", key: "created_at", render: v => new Date(v).toLocaleString() },
    {
      title: "Actions", key: "actions",
      render: (_, r) => (
        <Popconfirm title="Remove this training document?" onConfirm={() => handleDelete(r.id)}>
          <Button danger icon={<DeleteOutlined />} size="small">Remove</Button>
        </Popconfirm>
      )
    }
  ];

  return (
    <div>
      <Title level={4}>Training — Ingest Labeled Documents</Title>

      <Alert
        style={{ marginBottom: 20 }}
        type="info"
        showIcon
        message="How training works"
        description="Upload labeled PDFs for each classification. These become the example bank used to improve classification accuracy via few-shot retrieval."
      />

      <Card title="Upload Training Documents" style={{ marginBottom: 24 }}>
        <Steps
          size="small"
          style={{ marginBottom: 20 }}
          items={[
            { title: "Select Classification", status: selectedClassification ? "finish" : "process" },
            { title: "Upload PDFs", status: fileList.length > 0 ? "finish" : "wait" },
            { title: "Ingest", status: "wait" },
          ]}
        />

        <Space direction="vertical" style={{ width: "100%" }} size="large">
          <div>
            <Text strong>Step 1: Select Classification</Text>
            <Select
              style={{ width: "100%", marginTop: 8 }}
              placeholder="Choose a classification for these documents"
              options={clsOptions}
              onChange={setSelectedClassification}
              value={selectedClassification}
            />
          </div>

          <div>
            <Text strong>Step 2: Upload PDFs</Text>
            <Dragger
              style={{ marginTop: 8 }}
              multiple
              accept=".pdf"
              fileList={fileList}
              beforeUpload={() => false}
              onChange={({ fileList: fl }) => setFileList(fl)}
            >
              <p className="ant-upload-drag-icon"><InboxOutlined /></p>
              <p className="ant-upload-text">Click or drag PDF files here</p>
              <p className="ant-upload-hint">Multiple files supported. Each will be embedded and stored as a training example.</p>
            </Dragger>
          </div>

          <Button
            type="primary"
            loading={uploading}
            disabled={!selectedClassification || fileList.length === 0}
            onClick={handleIngest}
            icon={<UploadOutlined />}
          >
            Ingest {fileList.length > 0 ? `${fileList.length} document(s)` : "Documents"}
          </Button>
        </Space>
      </Card>

      <Card title={`Training Documents (${documents.length})`}>
        <Table
          dataSource={documents}
          columns={columns}
          rowKey="id"
          loading={loadingDocs}
          pagination={{ pageSize: 10 }}
        />
      </Card>
    </div>
  );
}
