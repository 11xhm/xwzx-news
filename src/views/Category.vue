<template>
  <div class="page category-page">
    <van-nav-bar
      :title="$t('common.allCategories')"
      :left-text="$t('common.back')"
      left-arrow
      fixed
      class="category-nav"
      @click-left="onClickLeft"
    />

    <div class="category-card">
      <van-grid :column-num="3" :border="false" :gutter="10">
        <van-grid-item
          v-for="category in displayCategories"
          :key="category.id"
          :text="getCategoryTranslation(category.name)"
          icon="newspaper-o"
          class="category-tile"
          @click="goToCategoryNews(category.id)"
        />
      </van-grid>
    </div>

    <tab-bar />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import TabBar from '../components/TabBar.vue'
import { useNewsStore } from '../store/modules/news'

const newsStore = useNewsStore()
const router = useRouter()
const { t } = useI18n()

const displayCategories = computed(
  () => (newsStore.categories || []).filter((category) => category.name !== '更多')
)

const onClickLeft = () => router.back()

const goToCategoryNews = (categoryId) => {
  newsStore.changeCategory(categoryId)
  router.push({ path: '/home', query: { categoryId } })
}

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
  更多: 'more',
}

const getCategoryTranslation = (categoryName) => {
  const key = CATEGORY_KEY_MAP[categoryName]
  return key ? t(`home.categories.${key}`) : categoryName
}
</script>

<style scoped>
.category-nav {
  box-shadow: 0 1px 0 var(--divider-color);
}

.category-card {
  margin: var(--space-md);
  padding: var(--space-md);
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

/* 把网格项做成一个个可点的方块 */
.category-tile :deep(.van-grid-item__content) {
  padding: 18px 0;
  border-radius: var(--radius-md);
  background: var(--brand-color-weak);
  transition: transform 0.16s ease;
}

.category-tile:active :deep(.van-grid-item__content) {
  transform: scale(0.95);
}

.category-tile :deep(.van-grid-item__icon) {
  font-size: 26px;
  color: var(--brand-color);
}

.category-tile :deep(.van-grid-item__text) {
  margin-top: 8px;
  font-size: var(--font-md);
  color: var(--text-regular);
  font-weight: 500;
}
</style>
