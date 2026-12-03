/**
 * API配置文件
 *
 * 安全说明：大模型的 API Key 一律保存在后端环境变量里，前端不再保存任何密钥。
 * 原先硬编码在 aiChatConfig 里的 Key 已移除。
 */

// API基础URL配置（部署时通过 .env 里的 VITE_API_BASE_URL 覆盖）
export const apiConfig = {
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
}
