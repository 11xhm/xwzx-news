<template>
  <article
    class="news-card pressable"
    :class="{ 'news-card--featured': featured }"
    @click="goToDetail"
  >
    <!-- 大图模式（首条）：封面在上，标题在下 -->
    <div v-if="showImage && featured" class="news-cover">
      <img :src="news.image" :alt="news.title" loading="lazy" @error="onImgError" />
    </div>

    <div class="news-body">
      <h3 class="news-title">{{ news.title }}</h3>

      <p v-if="showDesc" class="news-desc">{{ news.description }}</p>

      <div class="news-meta">
        <span v-if="categoryName" class="news-tag">{{ categoryName }}</span>
        <span class="news-author">{{ news.author || '佚名' }}</span>
        <span class="news-dot">·</span>
        <span>{{ formattedTime }}</span>
        <span class="news-views">
          <van-icon name="eye-o" />
          <span>{{ formatViews(news.views) }}</span>
        </span>
      </div>
    </div>

    <!-- 普通模式：缩略图在右 -->
    <div v-if="showImage && !featured" class="news-thumb">
      <img :src="news.image" :alt="news.title" loading="lazy" @error="onImgError" />
    </div>
  </article>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useNewsStore } from '../store/modules/news'
import { formatTime, formatViews, getCategoryName } from '../utils/format'

const props = defineProps({
  news: {
    type: Object,
    required: true,
  },
  // 首条新闻用大图卡片，视觉上更抓眼
  featured: {
    type: Boolean,
    default: false,
  },
})

const router = useRouter()
const newsStore = useNewsStore()

const imgFailed = ref(false)
const onImgError = () => {
  imgFailed.value = true
}

const showImage = computed(() => Boolean(props.news.image) && !imgFailed.value)
const showDesc = computed(() => !props.featured && Boolean(props.news.description))

// 分类名 / 相对时间 / 阅读数（格式化工具见 utils/format.js）
const categoryName = computed(() =>
  getCategoryName(newsStore.categories, props.news.categoryId)
)

const formattedTime = computed(() => formatTime(props.news.publishTime))

const goToDetail = () => {
  router.push(`/news/detail/${props.news.id}`)
}
</script>

<style scoped>
.news-card {
  display: flex;
  gap: var(--space-md);
  margin: 0 var(--space-md) var(--space-sm);
  padding: var(--space-md) var(--space-lg);
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.news-body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.news-title {
  margin: 0;
  font-size: var(--font-lg);
  font-weight: 600;
  line-height: 1.42;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
}

.news-desc {
  margin: 0;
  font-size: var(--font-sm);
  line-height: 1.5;
  color: var(--text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* ---------- 元信息行 ---------- */
.news-meta {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-top: auto;
  font-size: var(--font-xs);
  color: var(--text-secondary);
  min-width: 0;
}

.news-tag {
  flex-shrink: 0;
  padding: 1px 6px;
  font-size: var(--font-xs);
  color: var(--brand-color);
  background: var(--brand-color-weak);
  border-radius: var(--radius-sm);
}

.news-author {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 72px;
}

.news-dot {
  color: var(--text-placeholder);
}

.news-views {
  margin-left: auto;
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  gap: 2px;
}

/* ---------- 右侧缩略图 ---------- */
.news-thumb {
  flex-shrink: 0;
  width: 112px;
  height: 76px;
  border-radius: var(--radius-md);
  overflow: hidden;
  background: var(--bg-skeleton);
}

.news-thumb img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* ---------- 首条大图模式 ---------- */
.news-card--featured {
  flex-direction: column;
  gap: var(--space-md);
  padding: var(--space-md);
}

.news-cover {
  width: 100%;
  aspect-ratio: 16 / 9;
  border-radius: var(--radius-md);
  overflow: hidden;
  background: var(--bg-skeleton);
}

.news-cover img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.news-card--featured .news-title {
  font-size: var(--font-xl);
  font-weight: 700;
  line-height: 1.35;
}
</style>
