/**
 * 通用格式化工具（新闻列表、详情、收藏、历史等多个页面共用）
 */

/** 相对时间：1 小时内按分钟，24 小时内按小时，更久显示日期 */
export function formatTime(value) {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)

  const diffMinutes = Math.floor((Date.now() - date.getTime()) / 60000)
  if (diffMinutes < 1) return '刚刚'
  if (diffMinutes < 60) return `${diffMinutes}分钟前`
  if (diffMinutes < 60 * 24) return `${Math.floor(diffMinutes / 60)}小时前`

  const pad = (n) => String(n).padStart(2, '0')
  const monthDay = `${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
  return date.getFullYear() === new Date().getFullYear()
    ? monthDay
    : `${date.getFullYear()}-${monthDay}`
}

/** 阅读数：过万显示「x.x万」 */
export function formatViews(views) {
  const count = Number(views) || 0
  if (count >= 10000) return `${(count / 10000).toFixed(1)}万`
  return String(count)
}

/** 从分类列表里找出某条新闻的分类名 */
export function getCategoryName(categories, categoryId) {
  const list = categories || []
  const matched = list.find((item) => item.id === categoryId)
  return matched ? matched.name : ''
}
