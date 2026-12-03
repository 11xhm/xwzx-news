<template>
  <div class="page page--no-tabbar">
    <van-nav-bar
      title="我的收藏"
      left-text="返回"
      left-arrow
      right-text="清空"
      fixed
      @click-left="onClickLeft"
      @click-right="onClickClear"
    />

    <div v-if="list.length" class="list">
      <div
        v-for="item in list"
        :key="item.id"
        class="row-card pressable"
        @click="goToNewsDetail(item.id)"
      >
        <div class="row-card__body">
          <h4 class="row-card__title">{{ item.title }}</h4>
          <div class="row-card__meta">
            <span>{{ item.author || '佚名' }}</span>
            <span class="dot">·</span>
            <span>{{ formatTime(item.publishTime) }}</span>
          </div>
          <div v-if="item.favoriteTime" class="row-card__meta">
            收藏于 {{ item.favoriteTime }}
          </div>
        </div>

        <div v-if="item.image" class="row-card__thumb">
          <img :src="item.image" :alt="item.title" loading="lazy" />
        </div>

        <button class="row-del" aria-label="删除" @click.stop="confirmDelete(item.id)">
          <van-icon name="cross" />
        </button>
      </div>
    </div>

    <van-empty v-else description="暂无收藏内容" />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showDialog } from 'vant'
import { useFavoriteStore } from '../store/modules/favorite'
import { formatTime } from '../utils/format'

const router = useRouter()
const favoriteStore = useFavoriteStore()

const list = computed(() => favoriteStore.getFavorites || [])

const onClickLeft = () => router.back()
const goToNewsDetail = (id) => router.push(`/news/detail/${id}`)

const removeFavorite = async (id) => {
  const result = await favoriteStore.removeFavoriteApi(id)
  if (result.success) favoriteStore.removeFavorite(id)
}

const confirmDelete = (id) => {
  showDialog({
    title: '提示',
    message: '确定要删除这条收藏吗？',
    showCancelButton: true,
  }).then((action) => {
    if (action === 'confirm') removeFavorite(id)
  })
}

const onClickClear = async () => {
  showDialog({
    title: '提示',
    message: '确定要清空所有收藏吗？',
    showCancelButton: true,
  }).then(async (action) => {
    if (action === 'confirm') {
      const result = await favoriteStore.clearFavoritesApi()
      if (!result || !result.success) {
        console.log('清空收藏列表失败')
      }
    }
  })
}

onMounted(async () => {
  try {
    const result = await favoriteStore.getFavoriteListApi()
    if (!result || !result.success) {
      console.log('从本地存储加载收藏列表')
    }
  } catch (error) {
    favoriteStore.loadFavorites()
  }
})
</script>

<style scoped>
.list {
  padding-top: var(--space-md);
  padding-bottom: var(--space-md);
}

.dot {
  color: var(--text-placeholder);
}
</style>
