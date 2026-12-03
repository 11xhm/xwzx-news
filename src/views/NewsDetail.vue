<template>
  <div class="page page--no-tabbar detail-page">
    <van-nav-bar
      title="新闻详情"
      left-text="返回"
      left-arrow
      fixed
      @click-left="onClickLeft"
    />

    <template v-if="detail.id">
      <!-- 正文卡片 -->
      <article class="article card">
        <h1 class="article-title">{{ detail.title }}</h1>

        <div class="article-meta">
          <span v-if="categoryName" class="meta-tag">{{ categoryName }}</span>
          <span class="meta-author">{{ detail.author || '佚名' }}</span>
          <span class="meta-dot">·</span>
          <span>{{ formattedTime }}</span>
          <span class="meta-views">
            <van-icon name="eye-o" />
            <span>{{ formatViews(detail.views) }}</span>
          </span>
        </div>

        <div v-if="detail.image" class="article-cover">
          <img :src="detail.image" :alt="detail.title" />
        </div>

        <div class="article-content">
          <p v-for="(paragraph, index) in contentParagraphs" :key="index">
            {{ paragraph }}
          </p>
        </div>
      </article>

      <!-- 相关推荐 -->
      <section v-if="relatedNews.length" class="related">
        <h3 class="section-title">
          相关推荐
          <span class="section-title__extra">{{ relatedNews.length }} 条</span>
        </h3>

        <div
          v-for="item in relatedNews"
          :key="item.id"
          class="row-card pressable"
          @click="goToRelatedNews(item.id)"
        >
          <div class="row-card__body">
            <h4 class="row-card__title">{{ item.title }}</h4>
            <div class="row-card__meta">
              <span>{{ item.author || '佚名' }}</span>
            </div>
          </div>
          <div v-if="item.image" class="row-card__thumb">
            <img :src="item.image" :alt="item.title" loading="lazy" />
          </div>
        </div>
      </section>

      <!-- 悬浮收藏按钮 -->
      <button class="fav-fab" :class="{ 'fav-fab--on': isFavorite }" @click="toggleFavorite">
        <van-icon :name="isFavorite ? 'star' : 'star-o'" />
        <span class="fav-fab__text">{{ isFavorite ? '已收藏' : '收藏' }}</span>
      </button>
    </template>

    <van-empty v-else description="加载中…" />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useNewsStore } from '../store/modules/news'
import { useHistoryStore } from '../store/modules/history'
import { useFavoriteStore } from '../store/modules/favorite'
import { useUserStore } from '../store/user'
import { showToast } from 'vant'
import { formatTime, formatViews, getCategoryName } from '../utils/format'

const route = useRoute()
const router = useRouter()
const newsStore = useNewsStore()
const historyStore = useHistoryStore()
const favoriteStore = useFavoriteStore()
const userStore = useUserStore()

const detail = computed(() => newsStore.newsDetail || {})
const newsId = computed(() => Number(route.params.id))
const relatedNews = computed(() => detail.value.relatedNews || [])

const contentParagraphs = computed(() => {
  if (!detail.value.content) return []
  return detail.value.content.split('\n\n').filter((p) => p.trim())
})

const categoryName = computed(() =>
  getCategoryName(newsStore.categories, detail.value.categoryId)
)
const formattedTime = computed(() => formatTime(detail.value.publishTime))

const onClickLeft = () => {
  router.back()
}

const goToRelatedNews = (id) => {
  router.push(`/news/detail/${id}`)
}

const isFavorite = computed(() => favoriteStore.isFavorite(newsId.value))

const toggleFavorite = async () => {
  if (!userStore.getLoginStatus) {
    showToast({ message: '请先登录后再收藏', position: 'bottom' })
    router.push('/login')
    return
  }

  const status = await favoriteStore.toggleFavorite(detail.value)

  if (status === true) {
    showToast({ message: '已添加到收藏', position: 'bottom' })
  } else if (status === false) {
    showToast({ message: '已取消收藏', position: 'bottom' })
  } else {
    showToast({ message: '操作失败，请稍后重试', position: 'bottom' })
  }
}

onMounted(async () => {
  await newsStore.getNewsDetail(newsId.value)

  if (detail.value.id && userStore.getLoginStatus) {
    try {
      await historyStore.addHistoryApi(detail.value.id)
    } catch (error) {
      console.error('记录浏览历史API失败:', error)
    }
  }

  favoriteStore.loadFavorites()

  if (userStore.getLoginStatus && detail.value.id) {
    const result = await favoriteStore.checkFavoriteStatusApi(detail.value.id)
    if (result.success && !result.isLocal) {
      if (result.isFavorite && !favoriteStore.isFavorite(detail.value.id)) {
        favoriteStore.addFavorite(detail.value)
      } else if (!result.isFavorite && favoriteStore.isFavorite(detail.value.id)) {
        favoriteStore.removeFavorite(detail.value.id)
      }
    }
  }
})
</script>

<style scoped>
.detail-page {
  padding-bottom: 88px;
}

.article {
  margin: var(--space-md);
  padding: var(--space-lg);
}

.article-title {
  margin: 0 0 var(--space-md);
  font-size: 22px;
  font-weight: 700;
  line-height: 1.42;
  color: var(--text-primary);
}

.article-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: var(--space-md);
  font-size: var(--font-xs);
  color: var(--text-secondary);
}

.meta-tag {
  padding: 1px 6px;
  color: var(--brand-color);
  background: var(--brand-color-weak);
  border-radius: var(--radius-sm);
}

.meta-author {
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.meta-dot {
  color: var(--text-placeholder);
}

.meta-views {
  margin-left: auto;
  display: inline-flex;
  align-items: center;
  gap: 2px;
}

.article-cover {
  margin-bottom: var(--space-lg);
  border-radius: var(--radius-md);
  overflow: hidden;
  background: var(--bg-skeleton);
}

.article-cover img {
  display: block;
  width: 100%;
  height: auto;
}

.article-content {
  font-size: 16px;
  line-height: 1.9;
  color: var(--text-regular);
  letter-spacing: 0.2px;
}

.article-content p {
  margin: 0 0 18px;
  text-align: justify;
}

.article-content p:last-child {
  margin-bottom: 0;
}

.related {
  margin-top: var(--space-sm);
}

/* 悬浮收藏按钮 */
.fav-fab {
  position: fixed;
  right: 16px;
  bottom: calc(24px + var(--safe-area-inset-bottom));
  z-index: 20;
  display: flex;
  align-items: center;
  gap: 4px;
  height: 44px;
  padding: 0 16px;
  border: none;
  border-radius: var(--radius-full);
  background: var(--bg-card);
  color: var(--text-regular);
  font-size: var(--font-md);
  box-shadow: var(--shadow-float);
  cursor: pointer;
  transition: transform 0.16s ease, background-color 0.2s ease, color 0.2s ease;
}

.fav-fab:active {
  transform: scale(0.94);
}

.fav-fab--on {
  background: var(--brand-color);
  color: #fff;
}
</style>
