import { useState, useEffect } from "react";
import {
  Table, Button, Modal, Form, Input, Tag, Space, Popconfirm,
  message, Divider, Select, Card, Typography
} from "antd";
import { PlusOutlined, DeleteOutlined, EditOutlined } from "@ant-design/icons";
import { getClassifications, createClassification, deleteClassification } from "../services/api";

const { Title, Text } = Typography;

export default function ClassificationsPage() {
  const [classifications, setClassifications] = useState([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const [fields, setFields] = useState([{ field_name: "", field_type: "string", description: "" }]);

  const load = async () => {
    setLoading(true);
    try {
      const res = await getClassifications();
      setClassifications(res.data);
    } catch { message.error("Failed to load classifications"); }
    setLoading(false);
  };

  useEffect(() => { load(); }, []);

  const handleCreate = async (values) => {
    try {
      const payload = {
        name: values.name,
        description: values.description,
        keywords: values.keywords ? values.keywords.split(",").map(k => k.trim()).filter(Boolean) : [],
        field_schemas: fields.filter(f => f.field_name.trim()),
      };
      await createClassification(payload);
      message.success("Classification created");
      setModalOpen(false);
      form.resetFields();
      setFields([{ field_name: "", field_type: "string", description: "" }]);
      load();
    } catch { message.error("Failed to create classification"); }
  };

  const handleDelete = async (id) => {
    try {
      await deleteClassification(id);
      message.success("Deleted");
      load();
    } catch { message.error("Failed to delete"); }
  };

  const updateField = (index, key, value) => {
    setFields(prev => prev.map((f, i) => i === index ? { ...f, [key]: value } : f));
  };

  const columns = [
    { title: "Name", dataIndex: "name", key: "name", render: (v) => <strong>{v}</strong> },
    { title: "Description", dataIndex: "description", key: "description" },
    {
      title: "Keywords",
      dataIndex: "keywords",
      key: "keywords",
      render: (kws) => kws?.map(k => <Tag key={k} color="blue">{k}</Tag>)
    },
    {
      title: "Fields to Extract",
      dataIndex: "field_schemas",
      key: "field_schemas",
      render: (fs) => fs?.map(f => <Tag key={f.id} color="green">{f.field_name} ({f.field_type})</Tag>)
    },
    {
      title: "Actions",
      key: "actions",
      render: (_, record) => (
        <Popconfirm title="Delete this classification?" onConfirm={() => handleDelete(record.id)}>
          <Button danger icon={<DeleteOutlined />} size="small">Delete</Button>
        </Popconfirm>
      )
    }
  ];

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0 }}>Document Classifications</Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
          New Classification
        </Button>
      </div>

      <Table
        dataSource={classifications}
        columns={columns}
        rowKey="id"
        loading={loading}
        pagination={false}
      />

      <Modal
        title="Create Classification"
        open={modalOpen}
        onCancel={() => { setModalOpen(false); form.resetFields(); }}
        onOk={() => form.submit()}
        width={640}
        okText="Create"
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item name="name" label="Classification Name" rules={[{ required: true }]}>
            <Input placeholder="e.g. Invoice, Contract, Resume" />
          </Form.Item>
          <Form.Item name="description" label="Description">
            <Input.TextArea rows={2} placeholder="Brief description of this document type" />
          </Form.Item>
          <Form.Item name="keywords" label="Keywords (comma-separated)">
            <Input placeholder="e.g. invoice, payment, total amount, due date" />
          </Form.Item>

          <Divider>Fields to Extract</Divider>
          <Text type="secondary" style={{ display: "block", marginBottom: 12 }}>
            Define what structured fields to extract from documents of this type.
          </Text>

          {fields.map((field, index) => (
            <Card key={index} size="small" style={{ marginBottom: 8, background: "#fafafa" }}>
              <Space style={{ width: "100%" }} align="start">
                <Form.Item label="Field Name" style={{ marginBottom: 0, flex: 1 }}>
                  <Input
                    value={field.field_name}
                    onChange={e => updateField(index, "field_name", e.target.value)}
                    placeholder="e.g. vendor_name"
                  />
                </Form.Item>
                <Form.Item label="Type" style={{ marginBottom: 0, width: 100 }}>
                  <Select
                    value={field.field_type}
                    onChange={v => updateField(index, "field_type", v)}
                    options={[
                      { value: "string", label: "String" },
                      { value: "number", label: "Number" },
                      { value: "date", label: "Date" },
                    ]}
                  />
                </Form.Item>
                <Form.Item label="Description" style={{ marginBottom: 0, flex: 2 }}>
                  <Input
                    value={field.description}
                    onChange={e => updateField(index, "description", e.target.value)}
                    placeholder="What is this field?"
                  />
                </Form.Item>
                {fields.length > 1 && (
                  <Button
                    type="text"
                    danger
                    icon={<DeleteOutlined />}
                    style={{ marginTop: 22 }}
                    onClick={() => setFields(prev => prev.filter((_, i) => i !== index))}
                  />
                )}
              </Space>
            </Card>
          ))}

          <Button
            type="dashed"
            icon={<PlusOutlined />}
            onClick={() => setFields(prev => [...prev, { field_name: "", field_type: "string", description: "" }])}
          >
            Add Field
          </Button>
        </Form>
      </Modal>
    </div>
  );
}
