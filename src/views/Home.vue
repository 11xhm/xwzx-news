<template>
  <div class="home">
    <van-nav-bar :title="$t('home.title')" fixed class="home-nav" />

    <van-tabs
      v-model:active="activeTab"
      sticky
      swipeable
      animated
      :offset-top="46"
      :swipe-threshold="4"
      @change="onTabChange"
    >
      <!-- 用 Vant 官方的 nav-right 插槽放「更多」，替代原来绝对定位的 hack -->
      <template #nav-right>
        <div class="nav-more" @click="goToCategory">
          <van-icon name="wap-nav" />
        </div>
      </template>

      <van-tab
        v-for="category in displayCategories"
        :key="category.id"
        :title="getCategoryTranslation(category.name)"
      >
        <van-pull-refresh v-model="newsStore.refreshing" @refresh="onRefresh">
          <van-list
            v-model:loading="newsStore.loading"
            :finished="newsStore.finished"
            :finished-text="$t('home.noMore')"
            @load="onLoad"
          >
            <!-- 首屏骨架屏：避免白屏跳动 -->
            <template v-if="showSkeleton">
              <div v-for="n in 4" :key="n" class="skeleton-card">
                <div class="sk-line skeleton" style="width: 88%"></div>
                <div class="sk-line skeleton" style="width: 62%"></div>
                <div class="sk-line sk-meta skeleton" style="width: 38%"></div>
              </div>
            </template>

            <template v-else>
              <news-item
                v-for="(item, index) in newsStore.newsList"
                :key="item.id"
                :news="item"
                :featured="index === 0 && activeTab === 0"
              />
            </template>
          </van-list>
        </van-pull-refresh>
      </van-tab>
    </van-tabs>

    <tab-bar />
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import NewsItem from '../components/NewsItem.vue'
import TabBar from '../components/TabBar.vue'
import { useNewsStore } from '../store/modules/news'

const newsStore = useNewsStore()
const router = useRouter()
const route = useRoute()
const { t } = useI18n()

const activeTab = ref(0)

// 数据库里的分类直接展示（原来的「更多」是前端硬编码，已改为导航栏右侧按钮）
const displayCategories = computed(() =>
  (newsStore.categories || []).filter((category) => category.name !== '更多')
)

// 只在「首屏还没数据」时展示骨架屏，加载更多时不闪
const showSkeleton = computed(
  () => Boolean(newsStore.loading) && (newsStore.newsList || []).length === 0
)

const CATEGORY_KEY_MAP = {
  头条: 'headline',
  社会: 'society',
  国内: 'domestic',
  国际: 'international',
  娱乐: 'entertainment',
  体育: 'sports',
  军事: 'military',
  科技: 'technology',
  财经: 'finance',
}

const getCategoryTranslation = (categoryName) => {
  const key = CATEGORY_KEY_MAP[categoryName]
  return key ? t(`home.categories.${key}`) : categoryName
}

const onRefresh = () => newsStore.getNewsList(true)
const onLoad = () => newsStore.getNewsList()
const goToCategory = () => router.push('/category')

const onTabChange = (index) => {
  const category = displayCategories.value[index]
  if (category) newsStore.changeCategory(category.id)
}

/**
 * 根据路由上的 ?categoryId= 切换分类。
 * 返回是否成功切换，避免在 onMounted 里重复拉取列表。
 */
const applyRouteCategory = () => {
  const rawId = route.query.categoryId
  if (!rawId) return false
  const categoryId = parseInt(rawId, 10)
  const index = displayCategories.value.findIndex((item) => item.id === categoryId)
  if (index === -1) return false
  activeTab.value = index
  newsStore.changeCategory(categoryId)
  return true
}

watch(() => route.query.categoryId, applyRouteCategory)

onMounted(async () => {
  // 先拿分类，再决定要不要按路由参数切分类
  await newsStore.getCategories()
  const switched = applyRouteCategory()
  if (!switched && (newsStore.newsList || []).length === 0) {
    newsStore.getNewsList()
  }
})
</script>

<style scoped>
.home {
  min-height: 100vh;
  padding-top: var(--nav-height);
  padding-bottom: calc(var(--tabbar-height) + var(--safe-area-inset-bottom) + 8px);
  background: var(--bg-page);
}

.home-nav {
  box-shadow: 0 1px 0 var(--divider-color);
}

/* 导航栏右侧的「更多」入口 */
.nav-more {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 100%;
  font-size: 20px;
  color: var(--text-regular);
}

.home :deep(.van-tabs__wrap) {
  box-shadow: 0 1px 0 var(--divider-color);
}

.home :deep(.van-tab) {
  font-size: 14px;
}

.home :deep(.van-tab--active) {
  font-weight: 600;
}

/* 骨架屏卡片 */
.skeleton-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: var(--space-sm) var(--space-md) 0;
  padding: var(--space-md) var(--space-lg);
  background: var(--bg-card);
  border-radius: var(--radius-lg);
}

.sk-line {
  height: 15px;
}

.sk-meta {
  height: 11px;
}
</style>
